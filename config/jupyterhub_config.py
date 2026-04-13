import os
import tornado.web
import nativeauthenticator

c = get_config()
c.JupyterHub.db_url = 'sqlite:////data/jupyterhub.sqlite'

# Define que a URL base da plataforma agora começa com /saga/
c.JupyterHub.base_url = '/saga/'

# ==============================================================================
# IDENTIDADE VISUAL E UI (SAGA CUSTOMIZADO)
# ==============================================================================
# Definimos a lista oficial uma única vez para usar no Backend e no Frontend
lista_autorizados = ['thiago', 'david', 'kaio', 'renan', 'sadeck', 'breno', 'noeli']

# 1. Logo padrão e Mensagem (Para as páginas internas e Painel Admin)
c.JupyterHub.logo_file = '/srv/jupyterhub/branding/logo_saga.png'
c.JupyterHub.template_vars = {
    'announcement': 'Bem-vindo ao <b>SAGA</b> - Sistema de Análise Geoespacial da Amazônia (COEAM).',
    'lista_autorizados': lista_autorizados  # Enviando a lista para o HTML!
}

# 2. Injeção do HTML Customizado
c.JupyterHub.template_paths = [
    '/srv/jupyterhub/templates',
    f"{os.path.dirname(nativeauthenticator.__file__)}/templates"
]
c.NativeAuthenticator.template_paths = ['/srv/jupyterhub/templates']

# 3. Rota de Imagens
c.JupyterHub.extra_handlers = [
    (r'/custom/(.*)', tornado.web.StaticFileHandler, {'path': '/srv/jupyterhub/branding'})
]

# ==============================================================================
# AUTENTICAÇÃO E SEGURANÇA (Native Authenticator)
# ==============================================================================
c.JupyterHub.authenticator_class = 'nativeauthenticator.NativeAuthenticator'
c.Authenticator.admin_users = {'thiago'}
# Usando a nossa lista oficial como a barreira de segurança do Hub
c.Authenticator.allowed_users = set(lista_autorizados) 
c.NativeAuthenticator.open_signup = True

# ==============================================================================
# GATILHO DE INFRAESTRUTURA (Criação Dinâmica de Pastas)
# ==============================================================================
def create_dir_hook(spawner):
    username = spawner.user.name
    # Criamos a pasta física no servidor Ubuntu
    volume_path = f'/home/{username}'
    
    if not os.path.exists(volume_path):
        os.makedirs(volume_path, mode=0o755, exist_ok=True)
    
    # 🔥 O SEGREDO: Garantimos que o utilizador do Docker (1000) é dono de tudo
    # Isso resolve o erro de 'not writable' que vimos no log
    os.system(f'chown -R 1000:100 {volume_path}')

c.Spawner.pre_spawn_hook = create_dir_hook

# ==============================================================================
# ORQUESTRAÇÃO DE CONTAINERS E REDE
# ==============================================================================
# 1. Usa o ProfilesSpawner (Ele cria a interface visual do Carrossel)
c.JupyterHub.spawner_class = 'wrapspawner.ProfilesSpawner'

# 2. Define os Perfis com Nomenclatura Amazônica
c.ProfilesSpawner.profiles = [
    (
        "Açaí (2 vCPUs | 12 GB RAM)",     # Estrato Pequeno
        "m-large",                        # ID Interno intocado
        "dockerspawner.DockerSpawner",
        dict(
            mem_limit=12 * 1024**3,
            extra_host_config={'cpu_quota': 200000}
        )
    ),
    (
        "Seringueira (4 vCPUs | 24 GB RAM)", # Estrato Médio
        "m-xlarge",
        "dockerspawner.DockerSpawner",
        dict(
            mem_limit=24 * 1024**3,
            extra_host_config={'cpu_quota': 400000}
        )
    ),
    (
        "Samaúma (8 vCPUs | 48 GB RAM)",     # Estrato Gigante
        "m-2xlarge",
        "dockerspawner.DockerSpawner",
        dict(
            mem_limit=48 * 1024**3,
            extra_host_config={'cpu_quota': 800000}
        )
    )
]

# 3. Configurações Globais (Aplicadas a todos os perfis acima)
c.DockerSpawner.image = 'saga_worker:latest'
c.DockerSpawner.network_name = os.environ.get('DOCKER_NETWORK_NAME', 'saga_network')
c.JupyterHub.hub_ip = '0.0.0.0'
c.JupyterHub.hub_connect_ip = 'saga_hub'

# Forçando a porta e IP
c.Spawner.port = 8888
c.DockerSpawner.port = 8888
c.Spawner.ip = '0.0.0.0'
c.DockerSpawner.ip = '0.0.0.0'

# 🧹 REGRAS DE LIMPEZA E LOGOUT
# Destrói o container do Linux quando ele for parado (Libera a RAM para outros)
c.DockerSpawner.remove = True
# Para o container automaticamente quando o usuário clicar em Logout no painel
c.JupyterHub.shutdown_on_logout = True

c.Spawner.http_timeout = 600
c.Spawner.start_timeout = 600

# ==============================================================================
# GESTÃO DE VOLUMES E INJEÇÃO ESTÉTICA NO JUPYTERLAB
# ==============================================================================
# Aqui definimos TODOS os volumes em um único dicionário para não quebrar o ProfilesSpawner
c.DockerSpawner.volumes = {
    # 1. Mapeamento da pasta pessoal do usuário (Persistência de Dados)
    '/home/{username}': '/home/jovyan/work',
    
    # 2. Injeta a nossa logo por cima do ícone clássico (.ico)
    '/home/thiago/saga_platform/branding/logo_saga.png': '/opt/conda/share/jupyter/lab/static/favicon.ico',
    
    # 3. Injeta o arquivo que muda o nome da aba para "SAGA"
    '/home/thiago/saga_platform/config/page_config.json': '/opt/conda/share/jupyter/lab/settings/page_config.json'
}
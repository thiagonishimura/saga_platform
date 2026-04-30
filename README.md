# SAGA Platform - Sistema de Análise Geoespacial da Amazônia 🌍🛰️

O **SAGA Platform** é um ecossistema conteinerizado de alto desempenho desenvolvido no **INPE/COEAM** de Belém do Pará. A plataforma foi projetada para fornecer um ambiente de Ciência de Dados Geoespaciais robusto, escalável e de fácil distribuição, permitindo que pesquisadores, bolsistas e colaboradores executem análises complexas, utilizando um servidor robusto, diretamente do navegador.

## ✨ Diferenciais da Arquitetura SAGA

* **Implantação "Plug & Play":** Configurações de rede, limites de memória e identidade visual estão embutidos na imagem Docker. O sistema não depende de caminhos absolutos no servidor hospedeiro.
* **IDEs de Classe Mundial:** Integração nativa com **RStudio Server**, **VS Code** (v4.19.1 - versão estável homologada) e **QGIS Desktop** (via Remote Desktop).
* **Processamento Geoespacial Nativo:** Ambiente R otimizado com compilação em C++ para bibliotecas de alto impacto como `sits`, `terra`, `sf` e `randomForest`.
* **Ingestão de Big Data (Upload de 2GB):** Suporte nativo para upload de arquivos pesados (até 2 GB), ideal para grandes mosaicos de imagens multiespectrais.
* **Gestão Inteligente de Recursos:** Orquestração via JupyterHub com perfis de hardware dinâmicos (**Açaí**, **Seringueira** e **Samaúma**).
* **Persistência Garantida:** Embora os contêineres sejam efêmeros (removidos no logout para poupar recursos), os dados do usuário são mantidos em volumes persistentes, garantindo que nenhum trabalho seja perdido.

---

## 🛠️ Pré-requisitos e Configuração do Servidor Hospedeiro

A plataforma é agnóstica a hardware, mas o servidor físico (Ubuntu 22.04+ recomendado) deve possuir:

1. **Docker e Docker Compose V2** instalados.
2. **Git** para a clonagem do repositório.
3. **Servidor Web / Proxy Reverso (Nginx ou Apache)**.

### ⚠️ ATENÇÃO: Configuração Obrigatória para Uploads Grandes
Para que a plataforma consiga receber imagens de satélite (arquivos maiores que 1MB), você **DEVE** liberar o limite de upload na "porta de entrada" do seu servidor físico, caso contrário, ocorrerá o erro `413 Request Entity Too Large`.

* **Se estiver usando NGINX:**
  Edite o arquivo `/etc/nginx/nginx.conf` e adicione a seguinte diretiva dentro do bloco `http { ... }`:
  `client_max_body_size 2G;`
  *(Em seguida, reinicie: `sudo systemctl restart nginx`)*

* **Se estiver usando APACHE:**
  Edite o arquivo `/etc/apache2/apache2.conf` (ou o arquivo do seu VirtualHost) e adicione a diretiva:
  `LimitRequestBody 2147483648`
  *(Em seguida, reinicie: `sudo systemctl restart apache2`)*

---

## 🚀 Guia Rápido de Instalação (Deployment)

**1. Clonar o Repositório:**
```bash
git clone [https://github.com/thiagonishimura/saga_platform.git](https://github.com/thiagonishimura/saga_platform.git)
cd saga_platform
```

**2. Construir a Imagem de Processamento (Worker):**
*Atenção: Este passo compila as dependências em C++ (GDAL, GEOS, PROJ) e constrói o ambiente R do zero. O processo pode levar entre 20 a 40 minutos na primeira execução.*
```bash
docker build -t saga_worker:latest -f Dockerfile.worker .
```

**3. Configurar Permissões (Antes de Iniciar):**
Antes de subir o orquestrador, defina quem terá acesso à plataforma. Abra o arquivo `config/jupyterhub_config.py` e altere os dois parâmetros de segurança:
* Defina a lista de usuários autorizados a se cadastrar:
    `lista_autorizados = ['admin_user', 'user_1', 'user_2', 'user_3']`
* Defina qual desses usuários será o Administrador do Hub:
    `c.Authenticator.admin_users = {'admin_user'}`

**4. Iniciar a Plataforma (Orquestrador):**
```bash
docker compose up -d
```

**5. Acessar o Sistema:**
Navegue para `http://<IP_DO_SERVIDOR>:8000/saga/` no seu navegador web.
*(Os usuários listados no passo 3 poderão acessar a plataforma, criar a sua própria senha no primeiro login clicando em "Cadastre novo usuário" e receberão instantaneamente um cofre de dados isolado no caminho `/home/jovyan`)*.

*Lembrando que no momento de cadastrar a senha, o usuário deve informar o mesmo usuário fornecido e cadastrado na lista de autorizados do **passo 3**.*

---

## 👥 Gestão Contínua de Usuários

Após a plataforma estar em funcionamento, se desejar adicionar ou remover acessos:
1. Abra o arquivo `config/jupyterhub_config.py`.
2. Edite a `lista_autorizados`.
3. Aplique as regras reiniciando o Hub:
   ```bash
   docker restart saga_hub
   ```

---

## 🛡️ Configuração de Segurança para Domínio Local

Como o SAGA opera no domínio local `http://coeam.inpe.br`, navegadores baseados no Chromium (Chrome/Edge) bloqueiam recursos essenciais como **Service Workers** por padrão. Para garantir o funcionamento total do VS Code Web (botões de código e markdown), siga as instruções abaixo:

### Implementação via GPO (Active Directory)
Para administradores da rede COEAM, configure a seguinte política para que os usuários não precisem realizar ajustes manuais:

1. **Caminho**: `Configuração do Computador > Modelos Administrativos > Google > Google Chrome`
2. **Política**: *Origins or hostname patterns for which restrictions on insecure origins should not apply*
3. **Valor**: `http://coeam.inpe.br`

### Persistência de Extensões no Docker
As extensões do VS Code (Python, Jupyter) agora são instaladas em um diretório global (`/opt/vscode-extensions`) no `Dockerfile.worker`. Isso evita que as ferramentas "sumam" quando o volume da pasta `/home/jovyan` é montado.

### Troubleshooting: "Open in Text Editor"
Se o notebook Jupyter abrir apenas como texto, certifique-se de que a política de segurança acima está ativa acessando `chrome://policy` no navegador do cliente.

## 📂 Estrutura e Organização do Projeto

* `docker-compose.yml`: Definição da topologia de rede, serviços do JupyterHub e banco de dados SQLite.
* `Dockerfile.worker`: Receita completa de infraestrutura da imagem de processamento, incluindo IDEs, motores espaciais e injeções de parâmetros.
* `config/jupyterhub_config.py`: Regras de roteamento, definição de limites de CPU/RAM (Spawners), segurança e mapeamento de volumes persistentes.
* `branding/`: Logomarcas, ícones institucionais e identidades visuais injetadas na interface durante o *build*.

---
**Desenvolvido por:** Thiago Nisimura - INPE/COEAM
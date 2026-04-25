# SAGA Platform - Sistema de Análise Geoespacial da Amazônia 🌍🛰️

O **SAGA Platform** é um ecossistema conteinerizado de alto desempenho desenvolvido no **INPE/COEAM** de Belém do Pará. A plataforma foi projetada para fornecer um ambiente de Ciência de Dados Geoespaciais robusto, escalável e de fácil distribuição, permitindo que pesquisadores e alunos executem análises complexas diretamente do navegador.

## ✨ Diferenciais da Arquitetura SAGA

* **Implantação "Plug & Play":** Configurações de rede, limites de memória e identidade visual estão embutidos na imagem Docker. O sistema não depende de caminhos absolutos no servidor hospedeiro.
* **IDEs de Classe Mundial:** Integração nativa com **RStudio Server**, **VS Code** (v4.19.1 - versão estável homologada) e **QGIS Desktop** (via Remote Desktop).
* **Processamento Geoespacial Nativo:** Ambiente R otimizado com compilação em C++ para bibliotecas de alto impacto como `sits`, `terra`, `sf` e `randomForest`.
* **Ingestão de Big Data (Upload de 2GB):** Suporte nativo para upload de arquivos pesados (até 2 GB), ideal para grandes mosaicos de imagens multiespectrais.
* **Gestão Inteligente de Recursos:** Orquestração via JupyterHub com perfis de hardware dinâmicos (**Açaí**, **Seringueira** e **Samaúma**).
* **Persistência Garantida:** Embora os contêineres sejam efêmeros (removidos no logout para poupar recursos), os dados do usuário são mantidos em volumes persistentes (`saga-vault`), garantindo que nenhum trabalho seja perdido.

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

**3. Iniciar a Plataforma (Orquestrador):**
```bash
docker compose up -d
```

**4. Acessar o Sistema:**
Navegue para `http://<IP_DO_SERVIDOR>:8000/saga/` no seu navegador web.

---

## 👥 Gestão de Usuários e Permissões

O controle de acesso ao SAGA é estrito e gerenciado através da variável `lista_autorizados` no arquivo `jupyterhub_config.py`.

Para adicionar ou remover acesso de pesquisadores:
1. Abra o arquivo `config/jupyterhub_config.py`.
2. Edite a lista de logins autorizados (somente usuários listados podem criar uma senha na área de cadastro do usuário):
   ```python
   lista_autorizados = ['admin_user', 'user_1', 'user_2', 'user_3'] #Adicione quantos quiser
   ```
3. Reinicie apenas o contêiner do Hub para aplicar as novas regras:
   ```bash
   docker restart saga_hub
   ```

*(O usuário acessará a plataforma, criará sua própria senha no primeiro login e receberá instantaneamente um cofre de dados isolado no caminho `/home/jovyan`)*.

---

## 📂 Estrutura e Organização do Projeto

* `docker-compose.yml`: Definição da topologia de rede, serviços do JupyterHub e banco de dados SQLite.
* `Dockerfile.worker`: Receita completa de infraestrutura da imagem de processamento, incluindo IDEs, motores espaciais e injeções de parâmetros.
* `config/jupyterhub_config.py`: Regras de roteamento, definição de limites de CPU/RAM (Spawners) e mapeamento de volumes persistentes.
* `branding/`: Logomarcas, ícones institucionais e identidades visuais injetadas na interface durante o *build*.

---
**Desenvolvido por:** Thiago Nisimura - INPE/COEAM

FROM jupyterhub/jupyterhub:3.1.1

# Instalando as bibliotecas
RUN pip install --no-cache-dir dockerspawner jupyterhub-nativeauthenticator wrapspawner

# Copiando seus arquivos visuais
COPY ./branding /srv/jupyterhub/branding
COPY ./templates /srv/jupyterhub/templates
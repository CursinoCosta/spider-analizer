# Configurar o PostgreSQL no WSL (Windows Subsystem for Linux) e conectá-lo ao Windows é um excelente ambiente para desenvolvimento

Abaixo está o guia passo a passo, desde a instalação no terminal Linux até a conexão usando uma IDE no Windows e um script em Python.

---

## **Parte 1: Instalação do PostgreSQL no WSL**

Abra o seu terminal do WSL (geralmente Ubuntu) e siga os comandos:

**1. Atualize os pacotes do sistema:**

```bash
sudo apt update && sudo apt upgrade -y
```

**2. Instale o PostgreSQL e seus pacotes adicionais:**

```bash
sudo apt install postgresql postgresql-contrib -y
```

**3. Inicie o serviço do banco de dados:**

```bash
sudo service postgresql start
```

*(Nota: No WSL, o `systemctl` pode não funcionar dependendo da sua versão, por isso usamos o `service`).*

**4. Crie uma senha para o usuário padrão (`postgres`):**
Por padrão, o PostgreSQL não define uma senha para o usuário principal, o que impede o acesso via IDE.

```bash
sudo -u postgres psql
```

Dentro do prompt do banco (`postgres=#`), digite:

```sql
ALTER USER postgres PASSWORD 'sua_senha_aqui';
\q
```

---

## **Parte 2: Configuração de Rede para Acesso Externo**

Para que ferramentas instaladas no Windows (como IDEs e Python) consigam enxergar o banco rodando dentro do WSL, precisamos liberar o acesso nos arquivos de configuração.

**1. Descubra a versão do seu PostgreSQL:**
Para editar os arquivos, você precisa saber a versão instalada. Digite:

```bash
ls /etc/postgresql/
```

*(Isso vai retornar um número, como `14`, `15` ou `16`. Use esse número nos próximos passos).*

**2. Edite o arquivo `postgresql.conf`:**
Substitua o `14` pela sua versão:

```bash
sudo nano /etc/postgresql/14/main/postgresql.conf
```

Encontre a linha `#listen_addresses = 'localhost'` (você pode usar `Ctrl+W` para buscar). Remova o `#` do início e mude para `*`:

```text
listen_addresses = '*'
```

Salve (`Ctrl+O`, `Enter`) e saia (`Ctrl+X`).

**3. Edite o arquivo `pg_hba.conf`:**

```bash
sudo nano /etc/postgresql/14/main/pg_hba.conf
```

Vá até o final do arquivo e adicione a seguinte linha para permitir conexões via senha de qualquer IP (seguro para ambiente de desenvolvimento local):

```text
host    all             all             0.0.0.0/0               md5
```

Salve (`Ctrl+O`, `Enter`) e saia (`Ctrl+X`).

**4. Reinicie o serviço para aplicar as mudanças:**

```bash
sudo service postgresql restart
```

---

## **Parte 3: Acesso pelo Windows via IDE (Ex: DBeaver, DataGrip, pgAdmin)**

O WSL 2 mapeia automaticamente o `localhost` do Linux para o Windows. Portanto, configurar a sua IDE no Windows é simples:

1. Abra sua IDE favorita (recomendo o **DBeaver** pela simplicidade).
2. Crie uma nova conexão e selecione **PostgreSQL**.
3. Preencha os dados de conexão:
   * **Host:** `localhost`
   * **Port:** `5432` (porta padrão)
   * **Database:** `postgres`
   * **Username:** `postgres`
   * **Password:** *[A senha que você criou no Passo 1.4]*
4. Clique em **Test Connection**. Se tudo estiver certo, ele conectará com sucesso.

---

## **Parte 4: Acesso via Código Python**

Você pode rodar este código Python tanto no Windows quanto dentro do próprio WSL. Usaremos a biblioteca `psycopg2`, que é o driver mais popular do PostgreSQL para Python.

**1. Instale a biblioteca:**
Abra o terminal (Prompt de Comando do Windows ou o próprio WSL) e instale a versão binária:

```bash
pip install psycopg2-binary
```

**2. Script de Conexão Python:**
Crie um arquivo chamado `teste_db.py` e cole o código abaixo.

```python
import psycopg2
from psycopg2 import Error

try:
    # Parâmetros de conexão
    conexao = psycopg2.connect(
        host="localhost",
        port="5432",
        database="postgres",
        user="postgres",
        password="sua_senha_aqui" # Substitua pela sua senha
    )

    # Cria um cursor para executar comandos SQL
    cursor = conexao.cursor()
    
    # Busca a versão do PostgreSQL para confirmar a conexão
    cursor.execute("SELECT version();")
    versao_db = cursor.fetchone()
    
    print("Conexão bem-sucedida!")
    print(f"Você está conectado ao: {versao_db[0]}")

except Error as e:
    print(f"Erro ao conectar ao PostgreSQL: {e}")

finally:
    # Boas práticas: sempre fechar o cursor e a conexão
    if 'conexao' in locals() and conexao:
        cursor.close()
        conexao.close()
        print("Conexão com o banco encerrada.")
```

**3. Rode o script:**

```bash
python teste_db.py
```

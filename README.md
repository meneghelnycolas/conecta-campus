# 🎓 Conecta Campus

### Sistema de gerenciamento de empréstimos de materiais para laboratórios acadêmicos

O **Conecta Campus** é uma aplicação web desenvolvida para centralizar e facilitar o gerenciamento de empréstimos de materiais e equipamentos utilizados em aulas práticas e atividades laboratoriais de instituições de ensino.

O projeto busca substituir processos descentralizados, como planilhas, formulários isolados e registros manuais, por uma solução digital que proporcione maior organização, rastreabilidade e controle das movimentações de materiais.

---

## 📌 Sobre o projeto

Em ambientes acadêmicos, o empréstimo de materiais para aulas práticas exige comunicação entre alunos, professores e técnicos de laboratório.

Quando essas solicitações são realizadas por diferentes canais, podem ocorrer problemas como:

- Dificuldade para consultar a disponibilidade dos materiais.
- Falta de padronização nas solicitações.
- Perda de informações sobre empréstimos realizados.
- Dificuldade no acompanhamento dos prazos de devolução.
- Falta de controle sobre materiais danificados ou em manutenção.

O Conecta Campus surge como uma proposta de solução para esses desafios, promovendo a centralização das informações e a melhoria dos processos de gerenciamento dos laboratórios.

## 🎯 Objetivos

- Centralizar as solicitações de empréstimos de materiais.
- Facilitar a consulta e o gerenciamento da disponibilidade dos itens.
- Melhorar o acompanhamento dos empréstimos e das devoluções.
- Proporcionar maior organização aos responsáveis pelos laboratórios.
- Aumentar a transparência e a rastreabilidade das movimentações.

## ⚙️ Funcionalidades e escopo do sistema

O projeto contempla os seguintes processos:

| Funcionalidade | Descrição |
|---|---|
| Gestão de usuários | Organização dos usuários que interagem com o sistema. |
| Solicitação de empréstimos | Registro de pedidos de materiais para atividades acadêmicas. |
| Controle de materiais | Organização dos itens disponíveis para empréstimo. |
| Acompanhamento de solicitações | Consulta das informações e do andamento dos pedidos. |
| Controle de devoluções | Registro e acompanhamento da devolução dos materiais. |
| Gestão de ocorrências | Possibilidade de registrar problemas relacionados aos materiais, como danos e necessidade de manutenção. |

*Observação: os itens acima representam o escopo funcional do projeto e não significam necessariamente que todos estejam implementados na versão atual.*

## 🛠️ Tecnologias utilizadas

O projeto utiliza tecnologias voltadas ao desenvolvimento de aplicações web com Python.

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem de programação principal. |
| Django 6.1.4 | Framework para desenvolvimento web. |
| HTML | Estruturação das páginas. |
| Git | Controle de versão. |
| GitHub | Hospedagem e gerenciamento do código-fonte. |

## 📂 Estrutura do projeto

A organização atual do repositório contempla os seguintes diretórios e arquivos:

```text
conecta-campus/
│
├── config/
│   └── Configurações principais do projeto Django
│
├── emprestimos/
│   └── Módulo relacionado aos empréstimos
│
├── templates/
│   └── Templates das interfaces da aplicação
│
├── usuarios/
│   └── Módulo relacionado aos usuários
│
├── .gitignore
├── manage.py
└── requirements.txt
```

## 🚀 Como executar o projeto

Siga as etapas abaixo para executar a aplicação localmente.

### 1. Pré-requisitos

Antes de começar, certifique-se de possuir:

- Python instalado.
- Git instalado.
- Um editor de código, como Visual Studio Code.

### 2. Clonar o repositório

```bash
git clone https://github.com/meneghelnycolas/conecta-campus.git
```

### 3. Acessar a pasta do projeto

```bash
cd conecta-campus
```

### 4. Criar um ambiente virtual

**Windows:**

```bash
python -m venv venv
```

Ativar o ambiente:

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 5. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 6. Executar as migrações

```bash
python manage.py migrate
```

### 7. Iniciar o servidor

```bash
python manage.py runserver
```

Após iniciar o servidor, acesse:

http://127.0.0.1:8000/

## 🔄 Versionamento

O projeto utiliza **Git e GitHub** para controle de versão e gerenciamento do código-fonte.

O versionamento permite acompanhar a evolução do desenvolvimento, registrar alterações e manter o histórico das implementações.

Repositório: [github.com/meneghelnycolas/conecta-campus](https://github.com/meneghelnycolas/conecta-campus)

## 📈 Evolução do projeto

O Conecta Campus é um projeto em desenvolvimento, com foco na aplicação prática de conceitos de Engenharia de Software e desenvolvimento web.

Sua evolução envolve a estruturação da aplicação, organização dos módulos, implementação das funcionalidades e aprimoramento contínuo da solução.

## 👨‍💻 Autor

**Nycolas Meneghel**

Estudante de Engenharia de Software.

Projeto desenvolvido com o propósito de aplicar conhecimentos de desenvolvimento web, organização de sistemas e Engenharia de Software na construção de uma solução para o ambiente acadêmico.

---

<p align="center">
  <strong>Conecta Campus — Conectando pessoas, materiais e conhecimento.</strong>
</p>

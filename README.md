# Orcamento PDF

MVP em Flask para cadastro de clientes e emissão de orçamentos em PDF em português do Brasil.

## Funcionalidades

- Dashboard com indicadores rápidos.
- Cadastro detalhado de clientes.
- Criação de orçamentos com múltiplos itens.
- Geração de PDF com layout profissional.
- Armazenamento em memória para simplificar o MVP.
- Estrutura pronta para deploy no Render.

## Campos sugeridos para cadastro de clientes

- Tipo de cliente: pessoa física ou jurídica.
- Nome ou razão social.
- Nome fantasia.
- CPF ou CNPJ.
- Inscrição estadual.
- E-mail principal.
- Telefone fixo.
- WhatsApp.
- Nome do contato responsável.
- Cargo do contato.
- CEP, rua, número, complemento, bairro, cidade e estado.
- Preferência de contato.
- Status do cadastro.
- Observações comerciais.

## Campos sugeridos para o orçamento

- Número do orçamento.
- Data de emissão.
- Data de validade.
- Status.
- Título da proposta.
- Descrição resumida.
- Escopo detalhado.
- Responsável comercial.
- Itens com descrição, quantidade, unidade, valor unitário, desconto e total.
- Desconto geral.
- Frete.
- Impostos.
- Condições de pagamento.
- Prazo de entrega ou execução.
- Garantia.
- Observações finais.

## Estrutura do PDF

- Cabeçalho com dados da empresa.
- Bloco de identificação do orçamento.
- Bloco do cliente e do contato.
- Título e descrição da proposta.
- Tabela de itens.
- Resumo financeiro com total.
- Condições comerciais, prazo, garantia e observações.

## Executar localmente

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
flask --app app run
```

## Deploy no Render

- O projeto inclui `render.yaml`.
- O comando de inicialização é `gunicorn app:app`.
- Para manter dados após reinício, o próximo passo natural é migrar para PostgreSQL.

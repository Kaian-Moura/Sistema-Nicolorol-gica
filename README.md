# Sistema de Medição de Estação Nicolorológica IoT

Projeto em Python com Flask, SQLite e leitura serial para uma estação meteorológica simulada no Arduino/Wokwi.

## O que foi implementado

- Arduino enviando dados em JSON pela serial.
- Script Python lendo a serial e enviando os dados para a API.
- API Flask com rotas de criação, listagem, detalhe, atualização, exclusão e estatísticas.
- Banco SQLite com tabela `leituras` e WAL habilitado.
- Interface web com painel, histórico, detalhe, edição e gráfico temporal.
- Modo de simulação para quando não houver porta serial disponível.

## Arquitetura adotada

Arduino -> Serial USB -> `src/serial_reader.py` -> API Flask -> SQLite -> Interface web

Decisão do projeto: eu preferi desenvolver e validar o sistema em modo de simulação no Wokwi, em vez de montar um protótipo físico real, para facilitar os testes, reduzir custo de hardware e garantir repetibilidade dos resultados.

Na primeira execução, se o banco estiver vazio, o próprio projeto gera leituras de exemplo automaticamente. Se a porta serial não estiver disponível, o leitor entra em modo de simulação e continua gerando dados realistas para teste.

## Estrutura do projeto

- `app.py` - ponto de entrada da aplicação Flask
- `src/app.py` - rotas e lógica do servidor
- `src/database.py` - CRUD do SQLite
- `src/serial_reader.py` - leitura serial e envio para a API
- `src/seed_db.py` - gera leituras de exemplo
- `src/schema.sql` - criação da tabela
- `templates/` - páginas HTML
- `static/` - CSS e JavaScript
- `arduino/estacao.ino` - sketch do Arduino
- `dados.db` - banco com leituras de exemplo

## Requisitos

- Python 3.10+.
- Flask.
- PySerial.
- Requests.

## Como executar no Windows

1. Abra o terminal na pasta do projeto.
2. Instale as dependências:

```bash
venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. Se quiser recriar o banco com dados de exemplo manualmente:

```bash
venv\Scripts\python.exe src\seed_db.py
```

4. Inicie o Flask:

```bash
venv\Scripts\python.exe app.py
```

ou use `run_flask.bat`.

5. Em outro terminal, rode o leitor serial:

```bash
venv\Scripts\python.exe src\serial_reader.py
```

ou use `run_serial.bat`.

6. Abra `http://127.0.0.1:5000`.

## Rotas principais

- `GET /` - painel principal com as últimas leituras.
- `GET /leituras` - histórico paginado.
- `POST /leituras` - cria uma leitura a partir de JSON.
- `GET /leituras/<id>` - detalhe da leitura.
- `PUT /leituras/<id>` - atualiza uma leitura.
- `DELETE /leituras/<id>` - remove uma leitura.
- `GET /api/estatisticas` - média, mínimo e máximo.
- `GET /api/leituras` - retorna leituras em JSON.

## Exemplo de POST

```bash
curl -X POST http://127.0.0.1:5000/leituras ^
  -H "Content-Type: application/json" ^
  -d "{\"temperatura\": 24.5, \"umidade\": 58.2, \"pressao\": 1012.4}"
```

## Projeto no Wokwi

![Montagem no Wokwi](arduino/sketch.png)

[Abrir projeto no Wokwi](https://wokwi.com/projects/460763168547946497)

## Vídeo do projeto funcionando

<video controls width="100%">
  <source src="static/img/metereologico.mp4" type="video/mp4">
  Seu navegador não suporta a reprodução de vídeo embutido.
</video>

[Baixar ou abrir o vídeo](static/img/metereologico.mp4)

## Observações para a entrega

- O banco `dados.db` já foi criado com mais de 30 leituras de exemplo.
- O gráfico temporal aparece na página inicial.
- O histórico permite excluir leituras e o detalhe permite abrir a edição.
- O projeto foi pensado para funcionar mesmo sem hardware físico, usando simulação.

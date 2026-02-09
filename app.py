from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__)

# Configurações
CAPACIDADE_MAXIMA_ESTOQUE = 1000.0  
historico_leituras = [] # Lista para armazenar as últimas 10 leituras

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/data', methods=['GET'])
def receive_data():
    # Log de depuração para ver no terminal do VS Code
    print(f"--- Nova requisição recebida em {datetime.now().strftime('%H:%M:%S')} ---")
    print(f"Argumentos da URL: {request.args}")

    # Tenta capturar o parâmetro 'peso' enviado pelo Pico
    peso_bruto = request.args.get('peso')
    
    
    if peso_bruto is not None:
        try:
            peso = float(peso_bruto)
            nova_leitura = {
                "peso": round(peso, 2),
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "estoque_porcentagem": min(max((peso / CAPACIDADE_MAXIMA_ESTOQUE) * 100, 0), 100)
            }
            
            # Adiciona ao topo da lista
            historico_leituras.insert(0, nova_leitura)
            
            # Mantém apenas as 10 últimas
            if len(historico_leituras) > 10:
                historico_leituras.pop()
                
            print(f"Sucesso: Peso {peso}g processado e salvo.")
            return "OK - Recebido", 200
        except ValueError:
            print(f"Erro: O valor '{peso_bruto}' não pôde ser convertido para número.")
            return "Erro: Valor invalido", 400
    else:
        print("Erro: Parâmetro 'peso' não encontrado na requisição.")
        return "Erro: Faltando parametro peso", 400

@app.route('/get_data')
def get_data():
    # Rota que o JavaScript consulta a cada 1 segundo
    return jsonify(historico_leituras)

if __name__ == '__main__':
    # host='0.0.0.0' permite que o Pico encontre o PC na rede local
    print("Servidor iniciando na porta 5000...")
    app.run(host='0.0.0.0', port=5000, debug=True)
from flask import Flask, redirect, request, url_for, render_template
import requests
import random

app = Flask(__name__)

API_URL = "http://127.0.0.1:8000"


def calcular_status(viajante):
    viagens = viajante.get("total_viagens", 0)

    chance_instavel = min(0.05 * viagens, 0.6)
    chance_desalinhado = min(0.1 * viagens, 0.8)

    r = random.random()

    if r < chance_instavel:
        return "instavel"
    elif r < chance_desalinhado:
        return "desalinhado"
    else:
        return "estavel"


@app.route('/')
def index():
    viajantes = requests.get(f"{API_URL}/viajantes").json()
    viagens = requests.get(f"{API_URL}/viagens").json()

    return render_template(
        'index.html',
        total_viajantes=len(viajantes),
        total_viagens=len(viagens)
    )


@app.route('/gestao')
def gestao():
    viajantes = requests.get(f"{API_URL}/viajantes").json()
    viagens = requests.get(f"{API_URL}/viagens").json()

    return render_template('gestao.html', viajantes=viajantes, viagens=viagens)


@app.route('/viagens')
def listar_viagens():
    viagens = requests.get(f"{API_URL}/viagens").json()
    return render_template('viagens.html', viagens=viagens)


@app.route('/viagens', methods=['POST'])
def criar_viagem():
    data = {
        "origem_temporal": request.form['origem_temporal'],
        "destino_temporal": request.form['destino_temporal'],
        "destino_espacial": request.form['destino_espacial'],
        "duracao_estadia": int(request.form['duracao_estadia']),
        "max_viajantes": int(request.form['max_viajantes']),
        "idade_min": int(request.form['idade_min']) if request.form['idade_min'] else None,
        "idade_max": int(request.form['idade_max']) if request.form['idade_max'] else None,
        "proibido_eventos_historicos": request.form.get("eventos_historicos") == "on",
        "requisitos_fisicos_psicologicos": request.form['requisitos_fisicos_psicologicos']
    }

    requests.post(f"{API_URL}/viagens", json=data)

    return redirect(url_for('listar_viagens'))


@app.route('/viagens/<int:id>')
def ver_viagem(id):
    viagem = requests.get(f"{API_URL}/viagens/{id}").json()
    return render_template('viagem_detail.html', viagem=viagem)


@app.route('/viagens/<int:id>/editar', methods=['GET', 'POST'])
def editar_viagem(id):
    if request.method == 'POST':
        data = {
            "idade_min": int(request.form['idade_min']) if request.form['idade_min'] else None,
            "idade_max": int(request.form['idade_max']) if request.form['idade_max'] else None,
            "proibido_eventos_historicos": request.form.get("eventos_historicos") == "on",
            "requisitos_fisicos_psicologicos": request.form['requisitos_fisicos_psicologicos']
        }

        # aqui usamos PATCH em vez de PUT
        requests.patch(f"{API_URL}/viagens/{id}", json=data)

        return redirect(url_for('listar_viagens'))

    viagem = requests.get(f"{API_URL}/viagens/{id}").json()
    return render_template('editar_viagem.html', viagem=viagem)



@app.route('/viagens/<int:id>/delete', methods=['POST'])
def apagar_viagem(id):
    requests.delete(f"{API_URL}/viagens/{id}")
    return redirect(url_for('listar_viagens'))


@app.route('/viajantes')
def listar_viajantes():
    viajantes = requests.get(f"{API_URL}/viajantes").json()

    viajantes_com_status = [
        (v, calcular_status(v)) for v in viajantes
    ]

    return render_template('viajantes.html', viajantes=viajantes_com_status)


@app.route('/viajantes', methods=['POST'])
def criar_viajante():
    data = {
        "nome": request.form['nome'],
        "email": request.form['email'],
        "data_nascimento": request.form['data_nascimento']
    }

    requests.post(f"{API_URL}/viajantes", json=data)

    return redirect(url_for('listar_viajantes'))

@app.route('/viajantes/<int:id>')
def ver_viajante(id):
    viajante = requests.get(f"{API_URL}/viajantes").json()
    viajante = next((v for v in viajante if v["id"] == id), None)
    if not viajante:
        return "Viajante não encontrado", 404
    
    marcacoes_all = requests.get(f"{API_URL}/marcacoes").json() 
    marcacoes = [m for m in marcacoes_all if m["viajante"]["id"] == id]
    status = calcular_status(viajante)
    return render_template("viajante_detail.html", viajante=viajante, marcacoes=marcacoes, status=status)

@app.route('/viajantes/<int:id>/editar', methods=['GET', 'POST'])
def editar_viajante(id):
    # GET
    if request.method == 'GET':
        viajante = requests.get(f"{API_URL}/viajantes").json()
        viajante = next((v for v in viajante if v["id"] == id), None)
        if not viajante:
            return "Viajante não encontrado", 404
        return render_template("editar_viajante.html", viajante=viajante)

    # POST
    data = {
        "nome": request.form['nome'],
        "email": request.form['email'],
        "data_nascimento": request.form['data_nascimento']
    }
    
    requests.put(f"{API_URL}/viajantes/{id}", json=data)
    return redirect(url_for('listar_viajantes'))


@app.route('/viajantes/<int:id>/delete', methods=['POST'])
def apagar_viajante(id):
    requests.delete(f"{API_URL}/viajantes/{id}")
    return redirect(url_for('listar_viajantes'))


@app.route('/marcacoes', methods=['POST'])
def criar_marcacao():
    data = {
        "viajante_id": int(request.form['viajante_id']),
        "viagem_id": int(request.form['viagem_id'])
    }

    response = requests.post(f"{API_URL}/marcacoes", json=data)

    if response.status_code != 200:
        return response.json()["detail"], 400

    return redirect(url_for('index'))


@app.route('/marcacoes')
def listar_marcacoes():
    marcacoes = requests.get(f"{API_URL}/marcacoes").json()
    return render_template('marcacoes.html', marcacoes=marcacoes)


@app.route('/marcacoes/<int:id>/delete', methods=['POST'])
def apagar_marcacao(id):
    requests.delete(f"{API_URL}/marcacoes/{id}")
    return redirect(url_for('listar_marcacoes'))


if __name__ == '__main__':
    app.run(debug=True)

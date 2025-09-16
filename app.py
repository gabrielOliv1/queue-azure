import os
from flask import Flask, request, render_template_string
from azure.storage.queue import QueueClient
from dotenv import load_dotenv

load_dotenv()

connection_string = os.getenv("AZURE_CONNECTION_STRING")
queue_name = os.getenv("QUEUE_NAME", "queue")

queue_client = QueueClient.from_connection_string(connection_string, queue_name)
queue_client.create_queue()

app = Flask(__name__)

HTML = """
<!doctype html>
<title>Azure Queue Demo</title>
<h2>Enviar mensagem</h2>
<form method="post" action="/send">
  <input name="msg" placeholder="Digite a mensagem" required>
  <button type="submit">Enviar</button>
</form>

<h2>Mensagens na fila</h2>
<ul>
{% for m in messages %}
  <li>{{m.content}}
    <form method="post" action="/delete" style="display:inline">
      <input type="hidden" name="id" value="{{m.id}}">
      <input type="hidden" name="receipt" value="{{m.pop_receipt}}">
      <button type="submit">Deletar</button>
    </form>
  </li>
{% endfor %}
</ul>
"""

@app.route("/", methods=["GET"])
def home():
    msgs = list(queue_client.receive_messages(messages_per_page=10).by_page())[0]
    return render_template_string(HTML, messages=msgs)

@app.route("/send", methods=["POST"])
def send():
    txt = request.form["msg"]
    queue_client.send_message(txt)
    return "Mensagem enviada! <a href='/'>Voltar</a>"

@app.route("/delete", methods=["POST"])
def delete():
    mid = request.form["id"]
    receipt = request.form["receipt"]
    queue_client.delete_message(mid, receipt)
    return "Mensagem deletada! <a href='/'>Voltar</a>"

if __name__ == "__main__":
    app.run(debug=True)
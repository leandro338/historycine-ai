document.getElementById("form-analise").addEventListener("submit", function (e) {
  e.preventDefault();

  const formData = new FormData(this);

  // Envia dados para /analisar (faz análise e cadastro)
  fetch("/analisar", {
    method: "POST",
    body: formData
  })
    .then(response => response.json())
    .then(data => {
      // Mostra resultado
      document.getElementById("resultado").innerHTML = `
        <div class="card">
          <h3>🎬 Resultado da Análise</h3>
          <img src="${data.poster}" alt="Pôster do Filme" style="width:150px; border-radius:8px; margin:10px auto; display:block;">
          <p><strong>Filme:</strong> ${data.filme}</p>
          <p><strong>Cena:</strong> ${data.cena}</p>
          <p><strong>Classificação:</strong> ${data.resultado}</p>

          <div class="feedback">
            <p>O modelo acertou?</p>
            <button onclick="enviarFeedback(1)" class="like">👍</button>
            <button onclick="enviarFeedback(0)" class="dislike">👎</button>
          </div>
        </div>
      `;
      window.dadosUltimaAnalise = data; // salva para feedback
    })
    .catch(error => console.error("Erro:", error));
});

function enviarFeedback(valor) {
  if (!window.dadosUltimaAnalise) return;

  fetch("/feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      ...window.dadosUltimaAnalise,
      feedback: valor
    })
  })
    .then(res => res.json())
    .then(data => {
      document.querySelector(".feedback").innerHTML = `<p>✅ ${data.mensagem}</p>`;
    })
    .catch(err => console.error("Erro no feedback:", err));
}

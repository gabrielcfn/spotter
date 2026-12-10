const status = document.querySelector("#api-status");
const result = document.querySelector("#api-result");
const retry = document.querySelector("#retry");

async function checkHealth() {
  retry.disabled = true;
  status.textContent = "Consultando a API…";
  result.textContent = "";

  try {
    const response = await fetch("/api/health", { cache: "no-store" });
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const data = await response.json();
    status.textContent = "API disponível.";
    result.textContent = JSON.stringify(data, null, 2);
  } catch {
    status.textContent = "Não foi possível consultar a API. Tente novamente.";
  } finally {
    retry.disabled = false;
  }
}

retry.addEventListener("click", checkHealth);
checkHealth();

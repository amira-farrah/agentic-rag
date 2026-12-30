// sends the question to web_app.py and shows the answer
const chat = document.getElementById("chat");
const input = document.getElementById("question");
const send = document.getElementById("send");
const thread = crypto.randomUUID();  // the number of this conversation, a new page has a new number and an empty memory
const TITLES = { single: "Single agent", multi: "Multi-agent" };

async function ask(question, system, box) {
  drawDesert(system);
  goTo(["you"], "");
  goTo(["agent"], TITLES[system] + " is working...");
  const response = await fetch("/ask?" + new URLSearchParams({ question, system, thread }));
  const result = await response.json();
  box.innerHTML += answerHtml(result.answer) + cardHtml(result.card) + pathHtml(result);
  await showPath(result);
}
async function askAll(question) {
  if (!question.trim() || send.disabled) return;
  const choice = document.querySelector("[name=system]:checked").value;
  const systems = choice === "both" ? ["single", "multi"] : [choice];
  document.getElementById("examples")?.remove();  // the examples are only for the first question
  input.value = "";
  send.disabled = true;  // one question at a time
  const titles = systems.map(s => `<div class="answer"><h3>${TITLES[s]}</h3></div>`).join("");
  chat.insertAdjacentHTML("beforeend", `<p class="question">${safe(question)}</p><div class="answers">${titles}</div>`);
  const boxes = chat.lastElementChild;
  boxes.previousElementSibling.scrollIntoView({ behavior: "smooth" });
  try {
    for (let i = 0; i < systems.length; i++) await ask(question, systems[i], boxes.children[i]);
  } catch (error) {
    now.textContent = "There is a problem, look at the terminal of web_app.py.";
  }
  send.disabled = false;
}
document.querySelector("form").addEventListener("submit", event => {
  event.preventDefault();  // without this the page is loaded again
  askAll(input.value);
});
document.querySelectorAll("#examples button").forEach(b => b.addEventListener("click", () => askAll(b.textContent)));
document.querySelectorAll("[name=system]").forEach(r => r.addEventListener("change", () => drawDesert(r.value)));
drawDesert("single");

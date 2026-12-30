// the desert : the caravan shows which sources and which agents were used
const desert = document.getElementById("desert");
const now = document.getElementById("now");
// each stop : its place from left to right, its picture and its name
const STOPS = {
  you: [60, "⛺", "question"], agent: [195, "🧭", "agent"],
  docs: [355, "🌴", "pdfs"], farm: [500, "🌴", "farm database"], web: [645, "🌴", "web"],
  critic: [800, "🔎", "critic"], compare: [935, "⚖️", "compares sources"],
};
const STOP_OF = { search_documents: "docs", query_sql: "farm", search_web: "web",
                  ask_documents_agent: "docs", ask_farm_agent: "farm", ask_web_agent: "web" };
const NAMES = { docs: "the pdfs", farm: "the farm database", web: "the web" };

function height(x) {  // the shape of the dunes
  return 125 + 16 * Math.sin(x / 75);
}
function drawDesert(system) {
  let ground = "M-800 190";  // wider than the picture, for the big screens
  for (let x = -800; x <= 1800; x += 20) ground += ` L${x} ${height(x)}`;
  let html = `<path d="M-800 190 L-800 90 Q-400 140 0 105 T800 100 T1800 100 L1800 190 Z" fill="#edc98a"/><path d="${ground} L1800 190 Z" fill="#dda853"/>`;
  for (const [id, [x, picture, name]] of Object.entries(STOPS)) {
    const text = system === "multi" ? { agent: "orchestrator", docs: "pdf agent", farm: "farm agent", web: "web agent" }[id] || name : name;
    html += `<g id="${id}" class="stop"><text class="picture" x="${x}" y="${height(x) + 4}">${picture}</text><text class="name" x="${x}" y="${height(x) + 30}">${text}</text></g>`;
  }
  // 3 camels at the same place, they separate when 3 sources are used
  for (let i = 0; i < 3; i++) html += `<g class="camel"><text transform="scale(-1 1)" class="camel">🐪</text></g>`;
  desert.innerHTML = html;
  walk(["you"]);
}
function walk(ids) {
  desert.querySelectorAll("g.camel").forEach((camel, i) => {
    const x = STOPS[ids[i] || ids[0]][0] - 42;
    camel.style.transform = `translate(${x}px, ${height(x) + 6}px)`;
  });
}
function goTo(ids, text) {  // the places before are done, the caravan is at these ones
  desert.querySelectorAll(".on").forEach(stop => stop.setAttribute("class", "stop done"));
  ids.forEach(id => document.getElementById(id).setAttribute("class", "stop on"));
  if (ids.length > 0) walk(ids);
  now.textContent = text;
}
function wait(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}
async function showPath(result) {  // when the answer is ready, the caravan shows the path of the agents
  const places = [...new Set(result.trace.map(t => STOP_OF[t.tool]))].filter(Boolean);
  if (places.length > 0) {
    goTo(places, "The agent searched in " + places.map(p => NAMES[p]).join(", ") + ".");
    await wait(1500);
  }
  if (result.reviews.length > 0) {
    const refused = result.reviews[0].startsWith("FIX");
    goTo(["critic"], refused ? "The critic asked for a correction." : "The critic accepted the answer.");
    await wait(1500);
  }
  if (result.card) goTo(["compare"], "The sources were compared.");
  await wait(1000);
  goTo([], "Finished.");
}

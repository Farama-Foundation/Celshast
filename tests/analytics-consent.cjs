// Run the rendered inline script without contacting Google. Observe the queue
// when the loader is inserted, including a loader that executes immediately.
const vm = require("node:vm");
const fs = require("node:fs");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const elements = [];
const requests = [];
const callbacks = {};
let stored = input.stored;
const window = {};
const document = {
  createElement(tag) {
    const element = {
      tag,
      children: [],
      classList: { add() {} },
      appendChild(child) {
        this.children.push(child);
      },
      addEventListener(event, callback) {
        this[event] = callback;
      },
      remove() {
        this.removed = true;
      },
    };
    elements.push(element);
    return element;
  },
  head: {
    appendChild(script) {
      requests.push({
        src: script.src,
        queue: window.dataLayer.map((entry) => Array.from(entry)),
      });
    },
  },
  body: { appendChild() {} },
  addEventListener(event, callback) {
    callbacks[event] = callback;
  },
};
const localStorage = {
  getItem() {
    if (input.blocked) throw new Error("Storage blocked");
    return stored;
  },
  setItem(key, value) {
    if (input.blocked) throw new Error("Storage blocked");
    stored = value;
  },
};
vm.runInNewContext(input.script, { window, document, localStorage });
callbacks.DOMContentLoaded?.();
const before = requests.length;
const banner = elements.find((element) => element.tag === "div");
if (input.choice) {
  const button = elements.find((element) => element.id === input.choice);
  button.click();
  if (input.repeat) button.click();
}
console.log(
  JSON.stringify({
    before,
    requests,
    stored,
    banner: Boolean(banner),
    removed: Boolean(banner?.removed),
  }),
);

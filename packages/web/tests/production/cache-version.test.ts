import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync, utimesSync } from "node:fs";
import { tmpdir } from "node:os";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { runInNewContext } from "node:vm";
import { offlinePublicAssets } from "../../vite.config";

let publicDirectory: string;
beforeEach(() => {
  publicDirectory = mkdtempSync(resolve(tmpdir(), "wordle-cache-version-"));
  cpSync(fileURLToPath(new URL("../../public/", import.meta.url)), publicDirectory, { recursive: true });
});
afterEach(() => rmSync(publicDirectory, { recursive: true, force: true }));

// Invoke the actual build hook with identical emitted application bytes; only
// temporary public fixtures change, never repository dictionaries or app code.
function source(reverse = false) {
  let emitted = "";
  const plugin = offlinePublicAssets() as unknown as {
    configResolved(config: { publicDir: string }): void;
    generateBundle(this: { emitFile(asset: { source: string }): void }, options: object, bundle: object): void;
  };
  plugin.configResolved({ publicDir: publicDirectory });
  const entries = [
    ["index.html", { type: "asset", source: "<div id=root></div>" }],
    ["assets/app.js", { type: "chunk", code: "console.log('fixed build')" }],
  ];
  plugin.generateBundle.call({ emitFile(asset) { emitted = asset.source; } }, {}, Object.fromEntries(reverse ? entries.reverse() : entries));
  return emitted;
}
const version = (text: string) => text.match(/const CACHE="([^"]+)"/)![1];

describe("content-based release cache versions", () => {
  it.each(["words_en.txt", "words_tr.txt", "words_en_possible.txt", "words_tr_possible.txt"])("invalidates the worker when only %s bytes change", name => {
    const original = source();
    const path = resolve(publicDirectory, name);
    const lines = readFileSync(path, "utf8").split("\n");
    [lines[0], lines[1]] = [lines[1], lines[0]];
    writeFileSync(path, lines.join("\n"));
    expect(version(source())).not.toBe(version(original));
    expect(source()).not.toBe(original); // Browser SW update detects changed source.
  });
  it.each(["themes/marvel.json", "themes/football.json"])("includes the existing themed dictionary %s", name => {
    const original = version(source());
    const path = resolve(publicDirectory, name);
    writeFileSync(path, readFileSync(path, "utf8") + "\n");
    expect(version(source())).not.toBe(original);
  });
  it("is deterministic, independent of bundle enumeration, timestamps and build directory", () => {
    const original = version(source());
    expect(version(source())).toBe(original);
    expect(version(source(true))).toBe(original);
    utimesSync(resolve(publicDirectory, "words_en.txt"), new Date(0), new Date(0));
    expect(version(source())).toBe(original);
    const second = mkdtempSync(resolve(tmpdir(), "wordle-cache-relocated-"));
    const first = publicDirectory;
    try {
      cpSync(publicDirectory, second, { recursive: true });
      publicDirectory = second;
      expect(version(source())).toBe(original);
    } finally { publicDirectory = first; rmSync(second, { recursive: true, force: true }); }
  });
  it("does not churn the cache when a non-allowlisted file changes", () => {
    const original = version(source());
    writeFileSync(resolve(publicDirectory, "not-offline.txt"), "not cached");
    expect(version(source())).toBe(original);
  });
  it("activates a dictionary-only update, removes the prior owned cache, and reads updated bytes offline", async () => {
    const stores = new Map<string, Map<string, string>>([["unrelated-cache", new Map([["/keep", "untouched"]])]]);
    const caches = {
      keys: async () => [...stores.keys()],
      delete: async (name: string) => stores.delete(name),
      open: async (name: string) => {
        if (!stores.has(name)) stores.set(name, new Map());
        return { addAll: async (files: string[]) => {
          for (const file of files) {
            const content = file.startsWith("/words_") ? readFileSync(resolve(publicDirectory, `.${file}`), "utf8") : "public asset";
            stores.get(name)!.set(file, content);
          }
        } };
      },
      match: async (request: { url: string } | string) => {
        const path = typeof request === "string" ? request : new URL(request.url).pathname;
        for (const store of stores.values()) if (store.has(path)) return new Response(store.get(path));
      },
    };
    const start = (script: string) => {
      const handlers = new Map<string, (event: any) => void>();
      runInNewContext(script, {
        caches, URL, Response,
        fetch: () => { throw new Error("Network is offline"); },
        self: { location: new URL("https://wordle.example/sw.js"),
          addEventListener: (name: string, handler: any) => handlers.set(name, handler),
          skipWaiting: async () => undefined, clients: { claim: async () => undefined } },
      });
      return handlers;
    };
    const lifecycle = async (handlers: ReturnType<typeof start>, name: string) => {
      let pending: Promise<unknown> | undefined;
      handlers.get(name)!({ waitUntil: (value: Promise<unknown>) => { pending = value; } });
      await pending;
    };
    const first = source();
    const oldWorker = start(first);
    await lifecycle(oldWorker, "install"); await lifecycle(oldWorker, "activate");
    const path = resolve(publicDirectory, "words_en.txt");
    const lines = readFileSync(path, "utf8").split("\n");
    [lines[0], lines[1]] = [lines[1], lines[0]];
    writeFileSync(path, lines.join("\n"));
    const second = source();
    const newWorker = start(second);
    await lifecycle(newWorker, "install"); await lifecycle(newWorker, "activate");
    expect(stores.has(version(first))).toBe(false);
    expect(stores.has(version(second))).toBe(true);
    expect(stores.get("unrelated-cache")!.get("/keep")).toBe("untouched");
    let response: Promise<Response> | undefined;
    newWorker.get("fetch")!({
      request: { method: "GET", url: "https://wordle.example/words_en.txt", mode: "cors" },
      respondWith: (value: Promise<Response>) => { response = value; },
    });
    expect(await (await response!).text()).toBe(lines.join("\n"));
    let apiHandled = false;
    newWorker.get("fetch")!({
      request: { method: "GET", url: "https://wordle.example/api/v1/auth/me", mode: "cors" },
      respondWith: () => { apiHandled = true; },
    });
    expect(apiHandled).toBe(false);
    expect([...stores.values()].flatMap(store => [...store.keys()]).some(path => path.startsWith("/api/"))).toBe(false);
  });
});

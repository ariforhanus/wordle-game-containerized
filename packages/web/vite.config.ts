import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

// Cache only an explicit list of public files. API responses never enter this cache.
export function offlinePublicAssets(): Plugin {
  let publicDirectory: string;
  return {
    name: "wordle-public-offline",
    apply: "build",
    configResolved(config) { publicDirectory = config.publicDir; },
    generateBundle(_options, bundle) {
      const publicFiles = [
        "/manifest.json", "/icons/icon-192.svg",
        "/words_en.txt", "/words_tr.txt",
        "/words_en_possible.txt", "/words_tr_possible.txt",
        "/dictionaries/NOTICE.md",
        "/themes/marvel.json", "/themes/football.json",
      ];
      const files = [
        "/",
        ...Object.keys(bundle)
          .filter((name) => !name.endsWith(".map"))
          .sort()
          .map((name) => `/${name}`),
        ...publicFiles,
      ];
      const hash = createHash("sha256");
      const include = (name: string, content: string | Uint8Array) => {
        const bytes = typeof content === "string" ? Buffer.from(content, "utf8") : content;
        hash.update(name).update("\0").update(String(bytes.length)).update("\0").update(bytes);
      };
      // Hash emitted bytes and allowlisted public bytes, never timestamps or paths
      // on the build machine. Dictionary-only releases must invalidate the cache.
      for (const name of Object.keys(bundle).filter(name => !name.endsWith(".map")).sort()) {
        const item = bundle[name];
        include(`/${name}`, item.type === "chunk" ? item.code : item.source);
      }
      for (const name of [...publicFiles].sort())
        include(name, readFileSync(resolve(publicDirectory, `.${name}`)));
      const version = hash.digest("hex").slice(0, 16);
      const source = `const CACHE="wordle-static-${version}";
const FILES=${JSON.stringify(files)};
self.addEventListener("install",event=>{event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(FILES)).then(()=>self.skipWaiting()));});
self.addEventListener("activate",event=>{event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key!==CACHE&&(key.startsWith("wordle-static-")||key.startsWith("workbox-precache-")||key==="api-cache")).map(key=>caches.delete(key)))).then(()=>self.clients.claim()));});
self.addEventListener("fetch",event=>{
 const url=new URL(event.request.url);
 if(event.request.method!=="GET"||url.origin!==self.location.origin||url.pathname.startsWith("/api/"))return;
 if(event.request.mode==="navigate"){
  event.respondWith(fetch(event.request).catch(()=>caches.match("/").then(response=>response||Response.error())));return;
 }
 if(!FILES.includes(url.pathname))return;
 event.respondWith(caches.match(event.request).then(response=>response||fetch(event.request)));
});`;
      this.emitFile({ type: "asset", fileName: "sw.js", source });
    },
  };
}
export default defineConfig({
  plugins: [react(), offlinePublicAssets()],
  server: {
    port: 3000,
    proxy: { "/api": { target: "http://localhost:8091", changeOrigin: true } },
  },
  build: { outDir: "dist", sourcemap: false, minify: "esbuild" },
});

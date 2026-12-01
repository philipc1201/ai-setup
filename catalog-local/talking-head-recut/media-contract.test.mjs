// Pins the media and re-framing contract of the shipped template against the
// HyperFrames contract (tested with CLI 0.10.4). Run: node --test media-contract.test.mjs
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import test from "node:test";

const read = (p) => readFileSync(new URL(p, import.meta.url), "utf8");
const root = read("./assets/template/index.html");
const card = read("./assets/template/compositions/card-01.html");

function tag(html, name, id) {
  const m = html.match(new RegExp(`<${name}\\b[^>]*\\bid="${id}"[^>]*>`, "i"));
  assert.ok(m, `expected <${name} id="${id}">`);
  return m[0];
}
function attr(t, a) {
  const m = t.match(new RegExp(`\\s${a}="([^"]*)"`, "i"));
  return m ? m[1] : null;
}
function scripts(html) {
  return [...html.matchAll(/<script>([\s\S]*?)<\/script>/gi)].map((m) => m[1]).join("\n");
}

test("the user's video carries its own sound and is the only program audio", () => {
  const video = tag(root, "video", "bg-video");
  assert.equal(attr(video, "data-has-audio"), "true");
  assert.doesNotMatch(video, /\bmuted\b/);
  assert.match(attr(video, "class"), /\bclip\b/);
  assert.equal(attr(video, "src"), "assets/input-video.mp4");
  assert.equal(attr(video, "data-start"), "0");
  const rootTag = tag(root, "div", "root");
  assert.equal(attr(video, "data-duration"), attr(rootTag, "data-duration"));
  assert.doesNotMatch(root, /<audio\b/i, "no second track of the same source");
});

test("the video's wrappers are untimed and only transformed or clipped", () => {
  for (const id of ["video-wrap", "video-move"]) {
    const t = tag(root, "div", id);
    assert.equal(attr(t, "data-start"), null, `${id} must not be timed`);
    assert.equal(attr(t, "class"), null, `${id} must not be a clip`);
  }
  const js = scripts(root);
  assert.doesNotMatch(js, /\b(left|top|width|height)\s*:/, "no layout-property tweens");
  assert.doesNotMatch(js, /\b(visibility|display|autoAlpha)\s*:/);
});

test("frameVars covers the rectangle by uniform scale and crops to it", () => {
  const js = scripts(root);
  const start = js.indexOf("function frameVars");
  let depth = 0;
  let end = js.indexOf("{", start);
  for (; end < js.length; end++) {
    if (js[end] === "{") depth++;
    if (js[end] === "}" && --depth === 0) break;
  }
  const make = (W, H, VW, VH) =>
    new Function("W", "H", "VW", "VH", `${js.slice(start, end + 1)}; return frameVars;`)(W, H, VW, VH);
  const frameVars = make(1080, 1920, 1080, 1920);
  const stack = frameVars({ x: 0, y: 0, w: 1080, h: 844, r: 0 });
  assert.deepEqual(stack.move, { x: 0, y: -538, scale: 1 });
  assert.equal(stack.clip, "inset(0px 0px 1076px 0px round 0px)");
  const pip = frameVars({ x: 738, y: 28, w: 312, h: 555, r: 16 });
  assert.ok(Math.abs(pip.move.scale - 555 / 1920) < 1e-9);
  assert.equal(pip.clip, "inset(28px 30px 1337px 738px round 16px)");
  const full = frameVars({ x: 0, y: 0, w: 1080, h: 1920, r: 0 });
  assert.deepEqual(full.move, { x: 0, y: 0, scale: 1 });

  // A 1920x1080 source on 1080x1920: #bg-video is the 3414x1920 cover box, so a
  // 16:9 pip window shows the whole picture and stack keeps the full source height.
  const wide = make(1080, 1920, 3414, 1920);
  const pip169 = wide({ x: 690, y: 28, w: 360, h: 203, r: 14 });
  assert.ok(Math.abs(pip169.move.scale - 203 / 1920) < 1e-9);
  assert.ok(3414 * pip169.move.scale <= 361 + 1e-9, "whole frame, at most 1 px cropped");
  assert.ok(Math.abs(wide({ x: 0, y: 0, w: 1080, h: 844, r: 0 }).move.scale - 844 / 1920) < 1e-9);
  assert.deepEqual(wide({ x: 0, y: 0, w: 1080, h: 1920, r: 0 }).move, { x: 0, y: 0, scale: 1 });
});

test("the script's video box matches #bg-video's CSS size", () => {
  const css = root.match(/#bg-video\s*{([^}]*)}/);
  assert.ok(css, "#bg-video rule");
  const px = (p) => Number(css[1].match(new RegExp(`(?:^|[;\\s])${p}:\\s*(-?[\\d.]+)px`))[1]);
  const m = scripts(root).match(/const VW = (\d+), VH = (\d+);/);
  assert.ok(m, "const VW, VH");
  assert.equal(Number(m[1]), px("width"));
  assert.equal(Number(m[2]), px("height"));
});

test("each card host mounts a scene whose ids and timeline key match", () => {
  const hosts = [...root.matchAll(/<div\b[^>]*data-composition-src="([^"]+)"[^>]*>/gi)];
  assert.ok(hosts.length >= 1);
  for (const [host, src] of hosts) {
    const id = attr(host, "id");
    assert.equal(attr(host, "data-composition-id"), id);
    assert.equal(src, `compositions/${id}.html`);
    assert.equal(attr(host, "data-track-kind"), "graphics");
    assert.ok(existsSync(new URL(`./assets/template/${src}`, import.meta.url)), src);
  }
  const body = card.slice(card.indexOf("<template>"));
  assert.match(body, /^<template>[\s\S]*<\/template>\s*$/);
  assert.match(card, /<div id="root" data-composition-id="card-01"/);
  assert.match(card, /window\.__timelines\["card-01"\] = tl;/);
  assert.doesNotMatch(scripts(card), /\btl\.from\(|\b(visibility|display|autoAlpha)\s*:/);
});

test("Chinese text has a Traditional Chinese face loaded from the project", () => {
  assert.match(card, /@font-face\s*{[^}]*font-family:\s*"Noto Sans HK";[^}]*src:\s*url\("assets\/fonts\/NotoSansHK-VF\.ttf"\)/);
  assert.ok(existsSync(new URL("./assets/vendor/gsap.min.js", import.meta.url)));
  assert.ok(!existsSync(new URL("./assets/fonts/LXGWWenKaiTC-400-latin.woff2", import.meta.url)));
});

test("docs drop the retired routes and follow the no-dash rule", () => {
  // NOTICE.md names the removed routes on purpose, so it is only held to the dash rule.
  const guide = ["./SKILL.md", "./references/DESIGN_INDEX.md"].map(read).join("\n");
  for (const retired of ["skills update talking-head-recut", "--skill=talking-head-recut", "BRIEF.md", "LXGW", "intent layer"]) {
    assert.ok(!guide.includes(retired), retired);
  }
  assert.doesNotMatch(guide + read("./NOTICE.md"), /[–—]|──| -- /);
});

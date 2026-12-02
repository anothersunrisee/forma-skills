#!/usr/bin/env node
/**
 * Zero-dependency NPX installer for fajarahnf-skills.
 * Supports:
 *   npx github:anothersunrisee/fajarahnf-skills
 *   npx github:anothersunrisee/fajarahnf-skills --local
 *   npx github:anothersunrisee/fajarahnf-skills --skill laporan-praktik-docx
 *   npx github:anothersunrisee/fajarahnf-skills --list
 */

const fs = require("fs");
const os = require("os");
const path = require("path");

const PKG_ROOT = path.resolve(__dirname, "..");
const SKILLS_SRC = path.join(PKG_ROOT, "skills");

function getAvailableSkills() {
  if (!fs.existsSync(SKILLS_SRC)) return [];
  return fs
    .readdirSync(SKILLS_SRC, { withFileTypes: true })
    .filter((d) => d.isDirectory() && fs.existsSync(path.join(SKILLS_SRC, d.name, "SKILL.md")))
    .map((d) => d.name)
    .sort();
}

function copyDirRecursive(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (entry.name === "__pycache__" || entry.name.startsWith(".tmp_")) continue;
    const srcPath = path.join(src, entry.name);
    const destPath = path.join(dest, entry.name);
    if (entry.isDirectory()) {
      copyDirRecursive(srcPath, destPath);
    } else {
      fs.copyFileSync(srcPath, destPath);
    }
  }
}

function printHelp(skills) {
  console.log(`
fajarahnf-skills — Anti-Slop & Evidence-Verified Document Skills Suite

Usage:
  npx github:anothersunrisee/fajarahnf-skills [options]
  npx skills add anothersunrisee/fajarahnf-skills

Options:
  --list               List available skills in this package
  --skill <name>       Install a single skill (repeatable)
  --local              Install into ./.agents/skills/ in the current project
  --global             Install into ~/.agents/skills/ (default) and ~/.gemini/config/skills/ if present
  --dest <dir>         Install into a custom directory
  -h, --help           Show this help message

Available skills (${skills.length}):
  - ${skills.join("\n  - ")}
`);
}

function main() {
  const args = process.argv.slice(2);
  const available = getAvailableSkills();

  if (args.includes("-h") || args.includes("--help")) {
    printHelp(available);
    process.exit(0);
  }

  if (args.includes("--list")) {
    console.log("Available skills:");
    for (const s of available) console.log(`  - ${s}`);
    process.exit(0);
  }

  const chosen = [];
  let mode = "global";
  let customDest = null;

  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--local") mode = "local";
    else if (a === "--global") mode = "global";
    else if (a === "--skill" && args[i + 1]) {
      chosen.push(args[++i]);
    } else if (a === "--dest" && args[i + 1]) {
      customDest = path.resolve(args[++i]);
    }
  }

  const targetsToInstall = chosen.length > 0 ? chosen : available;
  for (const name of targetsToInstall) {
    if (!available.includes(name)) {
      console.error(`[ERROR] Unknown skill "${name}". Available: ${available.join(", ")}`);
      process.exit(1);
    }
  }

  const destRoots = [];
  if (customDest) {
    destRoots.push(customDest);
  } else if (mode === "local") {
    destRoots.push(path.join(process.cwd(), ".agents", "skills"));
  } else {
    const home = os.homedir();
    destRoots.push(path.join(home, ".agents", "skills"));
    const geminiConfigSkills = path.join(home, ".gemini", "config", "skills");
    if (fs.existsSync(path.join(home, ".gemini", "config"))) {
      destRoots.push(geminiConfigSkills);
    }
  }

  for (const rootDir of destRoots) {
    for (const name of targetsToInstall) {
      const src = path.join(SKILLS_SRC, name);
      const dst = path.join(rootDir, name);
      copyDirRecursive(src, dst);
      console.log(`[OK] Installed ${name} -> ${dst}`);
    }
  }

  console.log("\nDone! Restart or refresh your AI coding agent to load the updated skills.");
}

main();

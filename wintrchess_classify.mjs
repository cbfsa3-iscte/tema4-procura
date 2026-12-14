import { readFile, writeFile } from "node:fs/promises";
import { getGameAnalysis } from "./wintrchess-local/shared/dist/lib/reporter/report.js";

const [inputPath, outputPath] = process.argv.slice(2);
if (!inputPath || !outputPath) {
    throw new Error("Usage: node wintrchess_classify.mjs <input.json> <output.json>");
}

const games = JSON.parse(await readFile(inputPath, "utf8"));

function attachParents(node, parent = undefined) {
    node.parent = parent;
    node.children ??= [];
    for (const child of node.children) attachParents(child, node);
    return node;
}

function mainlineMoves(root) {
    const moves = [];
    let node = root;
    while (node.children?.length) {
        node = node.children[0];
        moves.push({
            classification: node.state.classification ?? null,
            opening: node.state.opening ?? null
        });
    }
    return moves;
}

const results = games.map(serializedRoot => {
    const root = attachParents(serializedRoot);
    const analysis = getGameAnalysis(root, {
        includeBrilliant: true,
        includeCritical: true,
        includeTheory: true
    });
    return mainlineMoves(analysis.stateTree);
});

await writeFile(outputPath, JSON.stringify(results), "utf8");

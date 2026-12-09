import { useState } from 'react';
import './Etymology.css';

function buildTree(word, chain) {
    const toNode = ([Language, Word, Meaning]) => ({ Language, Word, Meaning });
    const root = { Language: 'English', Word: word };
    let node = root;
    for (const step of chain) {
        if (step.split) {
            node.DerivedFrom = step.split.map(toNode);
            break;
        }
        node.DerivedFrom = [toNode(step)];
        node = node.DerivedFrom[0];
    }
    return root;
}

const cache = {};

async function loadChains(word) {
    const key = word.toLowerCase().slice(0, 2).replace(/[^a-z0-9]/g, '-');
    cache[key] ??= fetch(`${import.meta.env.BASE_URL}ety/${key}.json`)
        .then((res) => res.json())
        .catch(() => ({}));
    const words = await cache[key];
    if (!Object.hasOwn(words, word)) return [];
    const data = words[word];
    // works whether you saved one chain per word or several
    return typeof data[0]?.[0] === 'object' ? data : [data];
}

async function expand(node, seen) {
    if (node.DerivedFrom) {
        await Promise.all(node.DerivedFrom.map((child) => expand(child, seen)));
        return;
    }
    if (!['English', 'en'].includes(node.Language)) return;
    if (seen.has(node.Word) || seen.size > 6) return; // prevents loops
    const [chain] = await loadChains(node.Word);
    if (!chain) return;
    node.DerivedFrom = buildTree(node.Word, chain).DerivedFrom;
    await expand(node, new Set([...seen, node.Word]));
}

function Node({ n }) {
    return (
        <li>
            <div className="ety-card">
                <small>{n.Language}</small>
                <strong>{n.Word}</strong>
                {n.Meaning && <em>“{n.Meaning}”</em>}
            </div>
            {n.DerivedFrom && (
                <ul>{n.DerivedFrom.map((c, i) => <Node key={i} n={c} />)}</ul>
            )}
        </li>
    );
}

export default function Etymology() {
    const [word, setWord] = useState('');
    const [result, setResult] = useState(null);

    async function search(e) {
        e.preventDefault();
        let w = word.trim();
        if (!w) return;
        let chains = await loadChains(w);
        if (!chains.length) {
            w = w.toLowerCase();
            chains = await loadChains(w);
        }
        const trees = chains.map((chain) => buildTree(w, chain));
        await Promise.all(trees.map((tree) => expand(tree, new Set([w]))));
        setResult(trees.length ? trees : 'none');
    }

    return (
        <>
            <form onSubmit={search} className="d-flex gap-2 mb-4">
                <input
                    className="form-control"
                    aria-label="Word"
                    placeholder="Try horse"
                    value={word}
                    onChange={(e) => setWord(e.target.value)}
                />
                <button className="btn btn-primary">Search</button>
            </form>
            {result === 'none' ? <p>No etymology found.</p>
                : result && result.map((tree, i) => (
                    <div className="tree mb-4" key={i}><ul><Node n={tree} /></ul></div>
                ))}
        </>
    );
}
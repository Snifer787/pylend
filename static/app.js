let editor;
let currentFile = "main.py";

require.config({ paths: { 'vs': 'https://cdn.jsdelivr.net/npm/monaco-editor@0.39.0/min/vs' } });

require(['vs/editor/editor.main'], function () {
    editor = monaco.editor.create(document.getElementById('editor'), {
        value: 'print("Hello from PyCharm-like IDE!")',
        language: 'python',
        theme: 'vs-dark',
        automaticLayout: true
    });
});

function loadFiles() {
    fetch("/files")
        .then(r => r.json())
        .then(files => {
            const list = document.getElementById("files");
            list.innerHTML = "";
            files.forEach(f => {
                let li = document.createElement("li");
                li.innerText = f;
                li.onclick = () => openFile(f);
                list.appendChild(li);
            });
        });
}

function openFile(name) {
    fetch("/open/" + name)
        .then(r => r.text())
        .then(code => {
            editor.setValue(code);
            currentFile = name;
        });
}

function newFile() {
    const name = prompt("File name:");
    fetch("/create/" + name);
    loadFiles();
}

function runCode() {
    fetch("/run", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ code: editor.getValue() })
    })
    .then(r => r.json())
    .then(d => {
        document.getElementById("output").innerText = d.output;
    });
}

loadFiles();

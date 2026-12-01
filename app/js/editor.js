let editor = null;

function initEditor() {
  const container = document.getElementById('editor-container');
  editor = CodeMirror(container, {
    mode: 'text/x-sql',
    theme: 'dracula',
    lineNumbers: true,
    indentWithTabs: true,
    smartIndent: true,
    matchBrackets: true,
    autofocus: true,
    extraKeys: {
      'Ctrl-Enter': runQuery,
      'Cmd-Enter': runQuery
    },
    placeholder: 'Write your SQL query here...\n\nTip: Press Ctrl+Enter to run.'
  });
}

function getQuery() { return editor ? editor.getValue().trim() : ''; }
function setQuery(sql) { if (editor) editor.setValue(sql); }
function getEditor() { return editor; }
function insertText(text) {
  if (!editor) return;
  editor.replaceSelection(text);
  editor.focus();
}

window.Editor = { initEditor, getQuery, setQuery, getEditor, insertText };
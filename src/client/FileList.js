export class FileList {
    constructor(root, { onFileClick, onDirClick, onDelete }) {
        this.root = root;
        this.onFileClick = onFileClick;
        this.onDirClick = onDirClick;
        this.onDelete = onDelete;
        this.root.innerHTML = `
            <div class="list-header">
            <h3 id="currentDir"></h3>
            <button id="deleteCurrentDirButton" class="delete-dir-btn">Delete This Dir</button>
            </div>
            <ul class="file-list-container"></ul>`;
        this.listElement = this.root.querySelector('.file-list-container');
        this.currentDir = '';

        this.deleteCurrentDirButton = this.root.querySelector('#deleteCurrentDirButton');
        this.deleteCurrentDirButton.addEventListener('click', () => {
            this.onDelete(this.currentDir);
        });
    }
    render(files, currentDir) {
        this.listElement.innerHTML = '';

        this.currentDir = currentDir;
        const currentDirLabel = this.root.querySelector('#currentDir');
        currentDirLabel.textContent = currentDir;

        this.deleteCurrentDirButton.style.display = currentDir === '/' ? 'none' : 'block';

        files.forEach(file => {
            const li = document.createElement('li');
            const a = document.createElement('a');

            a.href = '#';

            if (file.endsWith('/')) {
                const parts = file.split('/').filter(part => part.length > 0);
                a.textContent = parts[parts.length - 1] + '/';
            } else {
                a.textContent = file.split('/').pop();
            }

            a.className = 'file-link';
            a.onclick = (e) => {
                e.preventDefault();
                if (file.endsWith('/')) {
                    this.onDirClick(file);
                } else {
                    this.onFileClick(file);
                }
            }
            li.appendChild(a);
            this.listElement.appendChild(li);
        })

    }
}

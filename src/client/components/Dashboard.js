import { AuthService } from '../services/auth.service.js';
import { FileService } from '../services/file.service.js';
import { FileViewer } from './viewers/FileViewer.js';
import { FileList } from './FileList.js';
export class Dashboard {
    constructor(root) {
        this.root = root;
        this.root.innerHTML = `
        <header class="dashboard-header">
            <button class="logout-button">Logout</button>
        </header>
        <div class="main-content"></div>
        `;

        const urlParams = new URLSearchParams(window.location.search);
        const urlPath = urlParams.get('path');
        const savePath = window.localStorage.getItem('currentPath');

        this.container = this.root.querySelector('.main-content');
        this.currentPath = urlPath || savePath || '/';

        this.root.querySelector('.logout-button').onclick = () => {

            AuthService.clearToken();
            window.location.reload();
        };

        this.load();
    }
    async load() {
        try {
            if (!this.currentPath || this.currentPath.endsWith('/')) {
                await this.showFileList(this.currentPath);
            } else {
                await this.showFileViewer(this.currentPath);
            }
        } catch (error) {
            console.error(error);
            this.container.innerHTML = '<div>Failed to load files</div>';
        }
    }


    async showFileViewer(filePath) {
        this.updateUrl(filePath);
        this.container.innerHTML = '';
        const viewer = new FileViewer(this.container,
            {
                onBack: (parentPath) => {
                    console.log(`onBack: ${parentPath}`);
                    this.showFileList(parentPath);
                }
            });
        console.log(`showFileViewer: ${filePath}`);
        viewer.render(filePath);
    }

    async showFileList(dirPath) {
        this.updateUrl(dirPath);

        const files = await FileService.fetchFilePathes(dirPath);
        const fileList = new FileList(this.container, {
            onFileClick: (dirPath) => {
                this.showFileViewer(dirPath);
            },
            onDirClick: (dirPath) => {
                this.showFileList(dirPath);
            },
            onDelete: () => {
                this.deleteDir(dirPath);
            }
        });
        fileList.render(files, dirPath);
    }

    async deleteDir(dirPath) {
        if (!confirm(`Are you sure to delete ${dirPath}?`)) return;
        try {
            await FileService.deleteDir(dirPath);
            const parts = dirPath.split('/').filter(part => part);
            parts.pop();
            const parentPath = parts.length > 0 ? '/' + parts.join('/') + '/' : '/';

            console.log(`Delete dir: ${dirPath}`);
            console.log(`Move to: ${parentPath}`);
            this.currentPath = parentPath;
            this.showFileList(parentPath);
        } catch (err) {
            console.error(err);
        }
    }


    async updateUrl(path) {
        const url = new URL(window.location);
        url.searchParams.set('path', path);
        window.history.pushState({}, '', url);
    }
}

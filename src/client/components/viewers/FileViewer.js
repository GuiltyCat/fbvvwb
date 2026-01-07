import { ApiClient } from '../../core/api.client.js';
import { AudioPlayer } from './AudioPlayer.js';
import { ImageViewer } from './ImageViewer.js';

export class FileViewer {
    constructor(root, { onBack }) {
        this.root = root;
        this.onBack = onBack;
    }
    async render(filePath) {
        if (!filePath) {
            console.log('no file path');
            console.log(filePath);
            return;
        }
        const extension = filePath.split('.').pop().toLowerCase();
        const url = await ApiClient.getAuthorizedUrl(filePath);
        console.log(`${filePath} -> ${url}`);
        this.root.innerHTML = `
        <div class="file-viewer-container">
            <div class="viewer-header">
                <button class="back-button">Back</button>
                <span class="file-info">${filePath}</span>
            </div>
            <div class="file-viewer">
                ${this.getContentHtml(extension, url)}
            </div>
        </div>
        `;


        const pathParts = filePath.split('/');
        pathParts.pop();
        const parentPath = pathParts.join('/') + (pathParts.length > 0 ? '/' : '');

        const backButton = this.root.querySelector('.back-button');
        if (backButton) {
            backButton.addEventListener('click', () => {
                this.onBack(parentPath);
            })
        }

        switch (extension) {
            case 'jpg':
            case 'png':
            case 'jpeg':
            case 'gif':
                ImageViewer.init(this.root, url);
                break;
            case 'mp4':
            case 'mp3':
            case 'wav':
            case 'ogg':
                AudioPlayer.init(this.root, url);
                break;
        }
    }

    getContentHtml(extension, url) {
        switch (extension) {
            case 'jpg':
            case 'png':
            case 'jpeg':
            case 'gif':
                return ImageViewer.getHtml();
            case 'mp4':
                return `<video src="${url}" controls></video>`;
            case 'mp3':
            case 'wav':
            case 'ogg':
                return AudioPlayer.getHtml();
            default:
                return `<div>Unsupported file type: ${extension}</div>`;
        }
    }
}

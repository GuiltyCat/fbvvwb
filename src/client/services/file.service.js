import { ApiClient } from '../core/api.client.js';

export class FileService {
    static async fetchFilePathes(path) {
        return await ApiClient.request('GET', `list${path ? `?path=${path}` : ''}`);
    }

    static async fetchFile(path) {
        url = await ApiClient.getAuthorizedUrl('file');
        url.searchParams.set('path', path);
        return await fetch(url.href);
    }

    static async deleteDir(path) {
        console.log(`FileService.deleteDir: ${path}`);
        return await ApiClient.request('DELETE', `file${path ? `?path=${path}` : ''}`);
    }

}

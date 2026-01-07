import { CONFIG } from './config.js';
import { AuthService } from '../services/auth.service.js';

export class ApiClient {
    static async request(method, path, body) {
        const token = await AuthService.getToken();
        const response = await fetch(`${CONFIG.API_URL}/${path}`, {
            method: method,
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(body)
        });
        return response.json();
    }

    static async getAuthorizedUrl(path) {
        const shortLivedToken = await AuthService.generateShortLivedToken();

        const url = new URL(`${CONFIG.API_URL}/file`);
        url.searchParams.set('path', path);
        url.searchParams.set('token', shortLivedToken);
        return url.href;

    }
}

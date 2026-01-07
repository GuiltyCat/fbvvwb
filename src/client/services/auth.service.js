import { CONFIG } from '../core/config.js';
export class AuthService {
    static async login(username, password) {

        const formData = new URLSearchParams();
        formData.append('grant_type', 'password');
        formData.append('username', username);
        formData.append('password', password);

        try {
            console.log(`${CONFIG.API_URL}/token`);
            const response = await fetch(`${CONFIG.API_URL}/token`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded'
                },
                body: formData
            });
            const data = await response.json();
            console.log(data);
            if (data.access_token) {
                window.localStorage.setItem('api_token', data.access_token);
                return true;
            } else {
                return false;
            }
        } catch (error) {
            console.error(error);
            throw error;
        }

    }
    static async getToken() {
        try {
            const token = window.localStorage.getItem('api_token');
            return token;
        } catch (error) {
            return null;
        }

    }

    static async generateShortLivedToken() {
        const token = await AuthService.getToken();
        if (!token) {
            return null;
        }
        const response = await fetch(`${CONFIG.API_URL}/short_lived_token`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            }
        });
        const data = await response.json();
        return data.token;
    }

    static clearToken() {
        window.localStorage.removeItem('api_token');
    }
}

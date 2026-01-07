import { Dashboard } from './components/Dashboard.js';
import { LoginComponent } from './components/LoginComponent.js';

import { AuthService } from './services/auth.service.js';


const root = document.getElementById('app');
const token = await AuthService.getToken();
console.log(`token: ${token}`);
if (!token) {
    new LoginComponent(root);
} else {
    new Dashboard(root);
}

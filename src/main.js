import { Dashboard } from './Dashboard.js';
import { AuthService } from './auth.service.js';
import { LoginComponent } from './LoginComponent.js';


const root = document.getElementById('app');
const token = await AuthService.getToken();
console.log(`token: ${token}`);
if (!token) {
    new LoginComponent(root);
} else {
    new Dashboard(root);
}

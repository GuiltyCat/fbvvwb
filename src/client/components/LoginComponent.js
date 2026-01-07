import { AuthService } from '../services/auth.service.js';

export class LoginComponent {
    constructor(root) {
        this.root = root;
        this.render();
    }
    render() {
        this.root.innerHTML = `
        <div class="login-container">
        <h1>Login</h1>
        <div class="login-form">
        <div>
            <input type="text" class="username-input" placeholder="Username">
        </div>
        <div>
            <input type="password" class="password-input" placeholder="Password">
        </div>
        </div>
            <button class="login-button">Login</button>
            </div>
        </div>
        `;
        this.usernameInput = this.root.querySelector('.username-input');
        this.passwordInput = this.root.querySelector('.password-input');
        this.loginButton = this.root.querySelector('.login-button');

        this.loginButton.addEventListener('click', () => {
            this.login();
        });

    }

    async login() {
        try {
            const username = this.usernameInput.value;
            const password = this.passwordInput.value;
            const result = await AuthService.login(username, password);
            console.log(result);
            if (result) {
                alert('Login successful');
                window.location.reload();
            } else {
                alert('Login failed');
            }
        } catch (error) {
            console.error(error);
        }
    }

}


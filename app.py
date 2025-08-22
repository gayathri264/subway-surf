from flask import Flask, render_template_string, request, redirect, url_for, session # pyright: ignore[reportMissingImports]

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

login_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <title>Login - Subway Surf Game</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #111;
            color: white;
            display: flex;
            height: 100vh;
            justify-content: center;
            align-items: center;
        }
        .login-box {
            background: #222;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 10px #0ff;
        }
        input[type=text], input[type=password] {
            width: 100%;
            padding: 12px 8px;
            margin: 8px 0;
            border: none;
            border-radius: 5px;
        }
        button {
            width: 100%;
            padding: 12px;
            background: #0ff;
            border: none;
            color: #111;
            font-weight: bold;
            cursor: pointer;
            border-radius: 5px;
            font-size: 16px;
        }
        button:hover {
            background: #0cc;
        }
    </style>
</head>
<body>
    <div class="login-box">
        <h2>Login to Play</h2>
        <form method="POST" action="{{ url_for('login') }}">
            <input type="text" name="username" placeholder="Enter any username" required />
            <input type="password" name="password" placeholder="Enter any password" required />
            <button type="submit">Login</button>
        </form>
    </div>
</body>
</html>
"""

start_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <title>Start Game - Subway Surf</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #111;
            color: white;
            display: flex;
            flex-direction: column;
            height: 100vh;
            justify-content: center;
            align-items: center;
            margin: 0;
        }
        button {
            padding: 15px 30px;
            font-size: 24px;
            background: #0ff;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            color: #111;
            font-weight: bold;
        }
        button:hover {
            background: #0cc;
        }
        .welcome {
            margin-bottom: 40px;
            font-size: 28px;
        }
        a.logout {
            margin-top: 30px;
            color: #0ff;
            text-decoration: none;
            font-size: 18px;
        }
        a.logout:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="welcome">Welcome, {{ username }}!</div>
    <form action="{{ url_for('game') }}">
        <button type="submit">Start Game</button>
    </form>
    <a href="{{ url_for('logout') }}" class="logout">Logout</a>
</body>
</html>
"""

game_html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <title>Subway Surf Game</title>
    <style>
        html, body {
            margin: 0; padding: 0; height: 100%; overflow: hidden;
            font-family: Arial, sans-serif;
            background: url('https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=1350&q=80') no-repeat center center fixed;
            background-size: cover;
            color: white;
            user-select: none;
        }
        #gameCanvas {
            display: block;
            background: rgba(0, 0, 0, 0.4);
            margin: 40px auto;
            border-radius: 20px;
            box-shadow: 0 0 20px #0ff;
            background-blend-mode: multiply;
        }
        #info {
            text-align: center;
            margin-top: 10px;
            font-size: 20px;
            text-shadow: 1px 1px 3px #000;
        }
        a.logout {
            position: fixed;
            top: 10px;
            right: 10px;
            color: #0ff;
            text-decoration: none;
            font-size: 18px;
            background: rgba(0,0,0,0.5);
            padding: 8px 12px;
            border-radius: 5px;
        }
        a.logout:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <a href="{{ url_for('logout') }}" class="logout">Logout</a>
    <canvas id="gameCanvas" width="800" height="400"></canvas>
    <div id="info">Use LEFT/RIGHT arrows to move. SPACE to jump. Avoid obstacles!</div>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const groundY = 350;
let gameOver = false;
let score = 0;

class Player {
    constructor() {
        this.width = 40;
        this.height = 60;
        this.x = 50;
        this.y = groundY - this.height;
        this.dy = 0;
        this.gravity = 1.5;
        this.jumpForce = 20;
        this.isJumping = false;
        this.speed = 6;
        this.moveLeft = false;
        this.moveRight = false;
    }
    draw() {
        ctx.fillStyle = '#00ffff';
        ctx.fillRect(this.x, this.y, this.width, this.height);
        // eyes
        ctx.fillStyle = '#000';
        ctx.fillRect(this.x+10, this.y+20, 8, 8);
        ctx.fillRect(this.x+22, this.y+20, 8, 8);
    }
    update() {
        // horizontal movement
        if (this.moveLeft && this.x > 0) this.x -= this.speed;
        if (this.moveRight && this.x + this.width < canvas.width) this.x += this.speed;

        // vertical movement
        if (this.isJumping) {
            this.dy -= this.gravity;
            this.y -= this.dy;
            if (this.y >= groundY - this.height) {
                this.y = groundY - this.height;
                this.isJumping = false;
                this.dy = 0;
            }
        }
    }
    jump() {
        if (!this.isJumping) {
            this.isJumping = true;
            this.dy = this.jumpForce;
        }
    }
}

class Obstacle {
    constructor() {
        this.width = 30 + Math.random() * 20;
        this.height = 30 + Math.random() * 30;
        this.x = canvas.width + 50;
        this.y = groundY - this.height;
        this.speed = 8 + Math.random() * 3;
        this.color = '#ff4444';
    }
    draw() {
        ctx.fillStyle = this.color;
        ctx.fillRect(this.x, this.y, this.width, this.height);
    }
    update() {
        this.x -= this.speed;
    }
}

const player = new Player();
let obstacles = [];
let spawnTimer = 0;
let spawnInterval = 90;

function detectCollision(rect1, rect2) {
    return !(rect1.x > rect2.x + rect2.width ||
             rect1.x + rect1.width < rect2.x ||
             rect1.y > rect2.y + rect2.height ||
             rect1.y + rect1.height < rect2.y);
}

function gameLoop() {
    if (gameOver) {
        ctx.fillStyle = 'rgba(0,0,0,0.7)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = '#0ff';
        ctx.font = '48px Arial';
        ctx.textAlign = 'center';
        ctx.fillText('Game Over!', canvas.width/2, canvas.height/2 - 20);
        ctx.font = '32px Arial';
        ctx.fillText('Score: ' + score, canvas.width/2, canvas.height/2 + 30);
        ctx.font = '20px Arial';
        ctx.fillText('Press R to Restart', canvas.width/2, canvas.height/2 + 70);
        return;
    }

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw ground
    ctx.fillStyle = '#444';
    ctx.fillRect(0, groundY, canvas.width, canvas.height - groundY);

    player.update();
    player.draw();

    // Spawn obstacles
    spawnTimer++;
    if (spawnTimer > spawnInterval) {
        obstacles.push(new Obstacle());
        spawnTimer = 0;
        // Increase difficulty over time
        if (spawnInterval > 40) spawnInterval -= 1;
    }

    // Update obstacles
    for (let i = obstacles.length - 1; i >= 0; i--) {
        obstacles[i].update();
        obstacles[i].draw();

        // Remove obstacles off screen
        if (obstacles[i].x + obstacles[i].width < 0) {
            obstacles.splice(i, 1);
            score++;
        }

        // Check collision
        if (detectCollision(player, obstacles[i])) {
            gameOver = true;
        }
    }

    // Draw score
    ctx.fillStyle = '#0ff';
    ctx.font = '24px Arial';
    ctx.fillText('Score: ' + score, 10, 30);

    requestAnimationFrame(gameLoop);
}

// Controls
window.addEventListener('keydown', (e) => {
    if (e.code === 'ArrowLeft') {
        player.moveLeft = true;
    } else if (e.code === 'ArrowRight') {
        player.moveRight = true;
    } else if (e.code === 'Space') {
        player.jump();
    } else if (e.code === 'KeyR' && gameOver) {
        // Restart game
        gameOver = false;
        obstacles = [];
        score = 0;
        spawnInterval = 90;
        player.x = 50;
        player.y = groundY - player.height;
        player.isJumping = false;
        player.dy = 0;
        gameLoop();
    }
});

window.addEventListener('keyup', (e) => {
    if (e.code === 'ArrowLeft') {
        player.moveLeft = false;
    } else if (e.code === 'ArrowRight') {
        player.moveRight = false;
    }
});

// Start game loop
gameLoop();
</script>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        session['username'] = username
        return redirect(url_for('start'))
    else:
        return render_template_string(login_html)

@app.route('/start')
def start():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template_string(start_html, username=session['username'])

@app.route('/game')
def game():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template_string(game_html)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)

import { Player } from './Player';
import { Obstacle } from './Obstacle';
import { LevelManager } from './LevelManager';

export class Game {
    constructor(input, renderer) {
        this.input = input;
        this.renderer = renderer;
        this.levelManager = new LevelManager();

        this.jonah = new Player(300, 100, 'blue', {
            up: 'ArrowUp',
            down: 'ArrowDown',
            left: 'ArrowLeft',
            right: 'ArrowRight'
        });

        this.james = new Player(500, 100, 'red', {
            up: 'KeyW',
            down: 'KeyS',
            left: 'KeyA',
            right: 'KeyD'
        });

        this.obstacles = [];
        this.camera = { x: 0, y: 0 };
    }

    update(dt) {
        const currentLevel = this.levelManager.getCurrentLevel();
        this.jonah.maxSpeed = currentLevel.maxSpeed;
        this.james.maxSpeed = currentLevel.maxSpeed;

        // Cooperation Logic (Tether)
        const distY = Math.abs(this.jonah.y - this.james.y);
        const warningThreshold = 400;
        const maxSeparation = 600;

        if (distY > maxSeparation) {
            // Slow down the leader
            if (this.jonah.y > this.james.y) {
                this.jonah.speed *= 0.9; // Slow down Jonah
                this.jonah.maxSpeed = 100; // Cap max speed
            } else {
                this.james.speed *= 0.9; // Slow down James
                this.james.maxSpeed = 100;
            }
        } else if (distY > warningThreshold) {
            // Just a warning, maybe slight drag?
        }

        this.jonah.update(dt, this.input);
        this.james.update(dt, this.input);

        // Update Camera to follow the midpoint
        const midX = (this.jonah.x + this.james.x) / 2;
        const midY = (this.jonah.y + this.james.y) / 2;

        // Smooth camera movement
        this.camera.x += (midX - this.camera.x - this.renderer.canvas.width / 2) * 5 * dt;
        this.camera.y += (midY - this.camera.y - this.renderer.canvas.height / 3) * 5 * dt; // Keep players in top third

        // Level Manager Update (Generates obstacles)
        this.levelManager.update(this.camera.y, this.obstacles);

        // Cleanup old obstacles
        this.obstacles = this.obstacles.filter(obs => obs.y > this.camera.y - 500);

        // Collision Detection
        this.obstacles.forEach(obstacle => {
            if (obstacle.checkCollision(this.jonah)) {
                this.jonah.speed = 0; // Crash!
                this.jonah.color = 'orange'; // Visual feedback
            }
            if (obstacle.checkCollision(this.james)) {
                this.james.speed = 0; // Crash!
                this.james.color = 'orange';
            }
        });
    }

    render() {
        this.renderer.clear();

        this.renderer.ctx.save();
        this.renderer.ctx.translate(-this.camera.x, -this.camera.y);

        this.obstacles.forEach(obs => obs.render(this.renderer));
        this.jonah.render(this.renderer);
        this.james.render(this.renderer);

        this.renderer.ctx.restore();

        const level = this.levelManager.getCurrentLevel();
        this.renderer.drawText(`Level: ${level.name}`, 50, 50, level.color);
        this.renderer.drawText(`Jonah Speed: ${Math.round(this.jonah.speed)}`, 50, 80);
        this.renderer.drawText(`James Speed: ${Math.round(this.james.speed)}`, 50, 110);

        // Cooperation Warning
        const distY = Math.abs(this.jonah.y - this.james.y);
        if (distY > 400) {
            this.renderer.drawText("WAIT FOR ME!", this.renderer.canvas.width / 2 - 100, 150, 'red', '40px Arial');
        }
    }
}

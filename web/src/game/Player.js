export class Player {
    constructor(x, y, color, controls) {
        this.x = x;
        this.y = y;
        this.color = color;
        this.controls = controls; // { up, down, left, right }

        // Physics properties
        this.angle = Math.PI / 2; // Pointing down (0 is right, PI/2 is down)
        this.speed = 0;
        this.maxSpeed = 300;
        this.acceleration = 100; // Gravity/Slope effect
        this.turnSpeed = 3;
        this.friction = 0.98;
        this.radius = 15;
    }

    update(dt, input) {
        // Turning
        if (input.isDown(this.controls.left)) {
            this.angle -= this.turnSpeed * dt;
        }
        if (input.isDown(this.controls.right)) {
            this.angle += this.turnSpeed * dt;
        }

        // Clamp angle to keep them generally moving downhill (optional, but good for skiing)
        // Let's allow 360 for now, but gravity pulls them down.

        // Acceleration (Gravity pulls down, so if we are facing down, we speed up)
        // Simple model: Always accelerate, but friction slows us down.
        // "Pizza" / Brake
        if (input.isDown(this.controls.up)) {
            this.speed -= this.acceleration * 2 * dt;
        } else {
            // Gravity component based on how much we are facing down
            const gravityEffect = Math.sin(this.angle) * this.acceleration;
            if (gravityEffect > 0) {
                this.speed += gravityEffect * dt;
            }
        }

        // Friction
        this.speed *= this.friction;

        // Clamp speed
        if (this.speed < 0) this.speed = 0;
        if (this.speed > this.maxSpeed) this.speed = this.maxSpeed;

        // Velocity vector
        const vx = Math.cos(this.angle) * this.speed;
        const vy = Math.sin(this.angle) * this.speed;

        this.x += vx * dt;
        this.y += vy * dt;
    }

    render(renderer) {
        renderer.drawCircle(this.x, this.y, this.radius, this.color);

        // Draw skis based on angle
        const skiLen = 20;
        const skiOff = 5;

        renderer.ctx.save();
        renderer.ctx.translate(this.x, this.y);
        renderer.ctx.rotate(this.angle - Math.PI / 2); // Rotate to match angle (canvas 0 is right)

        // Left ski
        renderer.drawRect(-skiOff - 2, -10, 4, skiLen, 'black');
        // Right ski
        renderer.drawRect(skiOff - 2, -10, 4, skiLen, 'black');

        renderer.ctx.restore();
    }
}

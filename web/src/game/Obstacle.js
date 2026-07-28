export class Obstacle {
    constructor(x, y, type) {
        this.x = x;
        this.y = y;
        this.type = type; // 'tree', 'rock'
        this.radius = type === 'tree' ? 15 : 10;
        this.color = type === 'tree' ? 'green' : 'gray';
    }

    render(renderer) {
        if (this.type === 'tree') {
            // Simple Triangle Tree
            renderer.ctx.fillStyle = this.color;
            renderer.ctx.beginPath();
            renderer.ctx.moveTo(this.x, this.y - 20);
            renderer.ctx.lineTo(this.x - 15, this.y + 10);
            renderer.ctx.lineTo(this.x + 15, this.y + 10);
            renderer.ctx.fill();
        } else {
            // Rock
            renderer.drawCircle(this.x, this.y, this.radius, this.color);
        }
    }

    checkCollision(player) {
        const dx = this.x - player.x;
        const dy = this.y - player.y;
        const distance = Math.sqrt(dx * dx + dy * dy);
        return distance < (this.radius + player.radius);
    }
}

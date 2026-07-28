import { describe, it, expect, beforeEach, vi } from 'vitest';
import { Player } from './Player';
import { Obstacle } from './Obstacle';
import { LevelManager } from './LevelManager';

describe('Player', () => {
    let player;
    const mockRenderer = {
        drawCircle: vi.fn(),
        drawRect: vi.fn(),
        ctx: {
            save: vi.fn(),
            translate: vi.fn(),
            rotate: vi.fn(),
            restore: vi.fn()
        }
    };

    beforeEach(() => {
        player = new Player(100, 100, 'red', {});
    });

    it('should initialize with correct defaults', () => {
        expect(player.x).toBe(100);
        expect(player.y).toBe(100);
        expect(player.speed).toBe(0);
    });

    it('should accelerate when facing down (gravity)', () => {
        // Angle PI/2 is straight down
        player.angle = Math.PI / 2;
        const initialSpeed = player.speed;

        // Mock input (no keys pressed)
        const input = { isDown: () => false };

        player.update(0.1, input);

        expect(player.speed).toBeGreaterThan(initialSpeed);
    });

    it('should turn left when left key is pressed', () => {
        const initialAngle = player.angle;
        const input = { isDown: (key) => key === player.controls.left };
        player.controls.left = 'ArrowLeft';

        player.update(0.1, input);

        expect(player.angle).toBeLessThan(initialAngle);
    });
});

describe('Obstacle', () => {
    it('should detect collision', () => {
        const obstacle = new Obstacle(100, 100, 'tree');
        const player = { x: 100, y: 100, radius: 10 };

        expect(obstacle.checkCollision(player)).toBe(true);
    });

    it('should not detect collision when far away', () => {
        const obstacle = new Obstacle(100, 100, 'tree');
        const player = { x: 200, y: 200, radius: 10 };

        expect(obstacle.checkCollision(player)).toBe(false);
    });
});

describe('LevelManager', () => {
    it('should start at Green Circle', () => {
        const manager = new LevelManager();
        expect(manager.getCurrentLevel().name).toBe('Green Circle');
    });

    it('should advance level when camera moves past length', () => {
        const manager = new LevelManager();
        const level1Length = manager.getCurrentLevel().length;

        // Simulate camera moving past level length
        manager.update(level1Length + 100, []);

        expect(manager.getCurrentLevel().name).toBe('Blue Square');
    });
});

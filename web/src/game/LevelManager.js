import { Obstacle } from './Obstacle';

export class LevelManager {
    constructor() {
        this.levels = [
            { name: 'Green Circle', color: 'green', maxSpeed: 200, density: 0.002, length: 5000 },
            { name: 'Blue Square', color: 'blue', maxSpeed: 400, density: 0.005, length: 10000 },
            { name: 'Black Diamond', color: 'black', maxSpeed: 600, density: 0.01, length: 20000 }
        ];
        this.currentLevelIndex = 0;
        this.lastGeneratedY = 400;
    }

    getCurrentLevel() {
        return this.levels[this.currentLevelIndex];
    }

    update(cameraY, obstacles) {
        const level = this.getCurrentLevel();

        // Generate obstacles ahead of the camera
        const generateUntilY = cameraY + 1500; // Generate a bit ahead

        while (this.lastGeneratedY < generateUntilY) {
            this.lastGeneratedY += 50; // Step size

            // Chance to spawn obstacle based on density
            if (Math.random() < level.density * 50) { // Scale density by step
                const x = Math.random() * 1000 - 100; // Wide range
                const type = Math.random() > 0.7 ? 'rock' : 'tree';
                obstacles.push(new Obstacle(x, this.lastGeneratedY, type));
            }
        }

        // Check progression
        if (cameraY > level.length) {
            this.nextLevel();
        }
    }

    nextLevel() {
        if (this.currentLevelIndex < this.levels.length - 1) {
            this.currentLevelIndex++;
            this.lastGeneratedY += 500; // Gap between levels
        }
    }
}

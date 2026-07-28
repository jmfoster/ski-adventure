import './style.css';
import { GameLoop } from './engine/GameLoop';
import { Renderer } from './engine/Renderer';
import { Input } from './engine/Input';
import { Game } from './game/Game';

document.querySelector('#app').innerHTML = `
  <canvas id="gameCanvas"></canvas>
`;

const renderer = new Renderer('gameCanvas');
const input = new Input();
const game = new Game(input, renderer);

const loop = new GameLoop(
  (dt) => game.update(dt),
  () => game.render()
);

loop.start();

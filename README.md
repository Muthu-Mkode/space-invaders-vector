# Space Invaders: Vector

A sleek, classic arcade-style shooter built entirely from scratch using Python's standard `turtle` library. This project utilizes vector-based geometric graphics rather than external image sprites, showcasing a deep understanding of core Python rendering loops, collision mathematics, and state management.

## 🚀 Features

* **Zero Dependencies:** Built 100% using Python's standard library. No `pip install` required!
* **Algorithmic Auto-Pilot:** Includes a hidden 'secret' mode where the ship calculates optimal movement to intercept enemies and fire autonomously.
* **Persistent Data Tracking:** Automatically saves and loads your highest score and fastest completion time to local `.txt` files.
* **Dynamic Difficulty:** Enemies scale in speed and firing frequency across 5 progressive levels.
* **Destructible Environment:** Defensive bunkers degrade visually and structurally as they take hits from enemy and player fire.

## 🎮 Controls

* **Left / Right Arrows:** Move spaceship
* **Spacebar:** Fire projectile
* **Enter:** Start / Restart game
* **Ctrl + Shift + A:** Toggle secret Auto-Pilot developer mode

## 🛠️ Tech Stack

* **Language:** Python 3.x
* **Graphics:** Built-in `turtle` module (Vector graphics via Tkinter canvas)
* **Logic:** Custom collision detection and frame-rate handling

## 📦 Installation & Usage

Because this game relies purely on the Python standard library, setup is incredibly fast.

1. Clone the repository:
```bash
git clone https://github.com/Muthu-Mkode/space-invaders-vector.git
cd space-invaders-vector
```

2. Run the game:
```bash
python main.py
```



## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

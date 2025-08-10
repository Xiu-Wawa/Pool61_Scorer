# 🎱 Pool 61 Scorekeeper - Standalone Desktop App

A beautiful standalone desktop application for tracking Pool 61 games, built with Python and Tkinter.

## ✨ Features

- **🎮 Complete Game Logic**: Full Pool 61 implementation with all rules
- **🎨 Beautiful UI**: Modern dark theme with realistic pool ball designs
- **👥 Player Management**: Customizable player names
- **📊 Real-time Stats**: Live score tracking and strategy display
- **🔄 Game Controls**: Undo, miss/end turn, reset rack, and reset standings
- **🏆 Match Record**: Tracks games won by each player
- **💡 Strategy Display**: Shows how many balls each player needs to win
- **📱 Cross-platform**: Works on Windows, macOS, and Linux

## 🚀 Quick Start

### Option 1: Run Directly
```bash
# Download and run
python pool61_app.py
```

### Option 2: Install and Run
```bash
# Install the application
pip install .

# Run from anywhere
pool61
# or
pool61-scorekeeper
```

### Option 3: Development
```bash
# Clone and run
git clone <repository>
cd pool61-scorekeeper
python pool61_app.py
```

## 🎯 Game Rules

- **Objective**: Be the first player to score 61 points
- **Scoring**: Each ball is worth its number (1-15)
- **Turns**: Players take turns pocketing balls
- **Winning**: First player to reach or exceed 61 points wins
- **Strategy**: The app shows how many balls each player needs to win

## 🎮 How to Play

1. **Start the Application**: Run `python pool61_app.py`
2. **Enter Player Names**: Customize player names in the input fields
3. **Click Balls**: Click any available ball to pocket it
4. **End Turn**: Click "Miss / End Turn" when a player misses
5. **Track Progress**: Watch scores and strategy updates in real-time
6. **Use Controls**: Undo mistakes, reset racks, or reset standings

## 🎨 Interface Features

### **Ball Display**
- **Color-coded balls**: Each ball has its real pool ball color
- **Visual feedback**: Pocketed balls appear grayed out
- **Click to pocket**: Simply click any available ball

### **Player Stats**
- **Live scores**: Real-time score updates
- **Strategy display**: Shows balls needed to win
- **Match record**: Tracks games won by each player

### **Game Controls**
- **Undo**: Revert the last action (pocket or miss)
- **Miss / End Turn**: End current player's turn
- **Reset Rack**: Start a new game with same players
- **Reset Standings**: Clear the match record

### **Pocketed Balls**
- **Visual tracking**: See which balls each player has pocketed
- **List display**: Shows all pocketed balls for each player

## 🛠️ Technical Details

### **Requirements**
- Python 3.8 or higher
- Tkinter (included with Python)
- No external dependencies!

### **Architecture**
- **Pure Python**: No external libraries required
- **Tkinter GUI**: Native desktop interface
- **Object-oriented**: Clean, maintainable code structure
- **Cross-platform**: Works on Windows, macOS, and Linux

### **File Structure**
```
pool61-scorekeeper/
├── pool61_app.py      # Main application
├── setup.py           # Installation script
├── README.md          # This file
└── pool61_core.py     # Core game logic (optional)
```

## 🎯 Installation Options

### **For End Users**
```bash
# Simple run (no installation needed)
python pool61_app.py
```

### **For Developers**
```bash
# Install in development mode
pip install -e .

# Run with entry point
pool61
```

### **For Distribution**
```bash
# Build executable (requires pyinstaller)
pip install pyinstaller
pyinstaller --onefile --windowed pool61_app.py
```

## 🎨 Customization

### **Colors and Themes**
The app uses a dark theme with:
- **Background**: Dark gray (#121212)
- **Panels**: Medium gray (#2A2A2A)
- **Player 1**: Cyan accent (#00FFFF)
- **Player 2**: Magenta accent (#FF00FF)

### **Ball Colors**
Each ball is color-coded to match real pool balls:
- **Solids (1-8)**: Yellow, Blue, Red, Purple, Orange, Green, Maroon, Black
- **Stripes (9-15)**: White with colored stripes

## 🐛 Troubleshooting

### **Common Issues**

**"Tkinter not found"**
```bash
# On Ubuntu/Debian
sudo apt-get install python3-tk

# On macOS with Homebrew
brew install python-tk

# On Windows
# Tkinter is included with Python installation
```

**"Permission denied"**
```bash
# Make executable
chmod +x pool61_app.py

# Run with Python explicitly
python3 pool61_app.py
```

**"Window too small/large"**
- The app automatically sizes to 600x800 pixels
- Resize manually by dragging window corners
- All elements scale with window size

## 🚀 Advanced Usage

### **Command Line Options**
```bash
# Run with specific Python version
python3.9 pool61_app.py

# Run in background (Linux/macOS)
nohup python pool61_app.py &

# Run with custom Python path
/usr/local/bin/python pool61_app.py
```

### **Development Mode**
```bash
# Install development dependencies
pip install -e .[dev]

# Run tests (if available)
pytest

# Format code
black pool61_app.py

# Type checking
mypy pool61_app.py
```

## 🎯 Comparison with Web Version

| Feature | Standalone App | Web Version |
|---------|----------------|-------------|
| **Installation** | Python only | Browser only |
| **Dependencies** | None | PyScript |
| **Performance** | Native speed | Browser speed |
| **Offline** | ✅ Yes | ❌ No |
| **Updates** | Manual | Automatic |
| **Distribution** | Executable | Web hosting |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Pool 61 Rules**: Based on standard pool scoring rules
- **Tkinter**: Python's built-in GUI framework
- **Python Community**: For excellent documentation and examples

---

**🎱 Enjoy your Pool 61 games!** 🎱

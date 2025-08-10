#!/usr/bin/env python3
"""
Pool 61 Scorekeeper - Standalone Desktop Application
A beautiful desktop application for tracking Pool 61 games.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import math
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum


class BallColor(Enum):
    """Pool ball colors for visual representation."""
    YELLOW = "#FFFF00"
    BLUE = "#0066FF"
    RED = "#FF0000"
    PURPLE = "#800080"
    ORANGE = "#FF6600"
    GREEN = "#00CC00"
    MAROON = "#800000"
    BLACK = "#000000"
    WHITE = "#FFFFFF"


@dataclass
class Ball:
    """Represents a pool ball with its properties."""
    number: int
    color: BallColor
    is_solid: bool = True
    
    @property
    def display_color(self) -> str:
        """Get the display color for the ball."""
        if self.is_solid:
            return self.color.value
        else:
            return self.color.value  # For stripes, we'll use pattern


class Pool61Game:
    """Core game logic for Pool 61."""
    WIN_SCORE = 61
    
    def __init__(self):
        self.reset_game()
    
    def reset_rack(self):
        """Reset only the current rack, keeping standings intact."""
        self.balls = {i: None for i in range(1, 16)}
        self.scores = {"Player 1": 0, "Player 2": 0}
        self.pocketed = {"Player 1": [], "Player 2": []}
        self.current_player = "Player 1"
        self.history = []
        # Keep games_won intact - don't reset standings
    
    def reset_game(self):
        """Reset the game to initial state including standings."""
        self.balls = {i: None for i in range(1, 16)}
        self.scores = {"Player 1": 0, "Player 2": 0}
        self.pocketed = {"Player 1": [], "Player 2": []}
        self.current_player = "Player 1"
        self.history = []
        self.games_won = {"Player 1": 0, "Player 2": 0}
    
    def reset_standings(self):
        """Reset only the match standings."""
        self.games_won = {"Player 1": 0, "Player 2": 0}
    
    def pocket_ball(self, ball_number: int) -> bool:
        """Attempt to pocket a ball. Returns True if successful."""
        if (self.balls[ball_number] is None and 
            self.scores[self.current_player] < self.WIN_SCORE):
            
            # Record action for undo
            self.history.append({
                "type": "pocket",
                "ball": ball_number,
                "player": self.current_player
            })
            
            # Update game state
            self.balls[ball_number] = self.current_player
            self.scores[self.current_player] += ball_number
            self.pocketed[self.current_player].append(ball_number)
            
            # Check for win
            if self.scores[self.current_player] >= self.WIN_SCORE:
                self.games_won[self.current_player] += 1
                return True
            
            return True
        return False
    
    def end_turn(self):
        """End the current player's turn."""
        if self.scores[self.current_player] < self.WIN_SCORE:
            self.history.append({"type": "miss"})
            self.current_player = "Player 2" if self.current_player == "Player 1" else "Player 1"
    
    def undo(self) -> bool:
        """Undo the last action. Returns True if something was undone."""
        if not self.history:
            return False
        
        last_action = self.history.pop()
        
        if last_action["type"] == "pocket":
            ball_num = last_action["ball"]
            player = last_action["player"]
            
            if self.balls.get(ball_num) == player:
                self.balls[ball_num] = None
                self.scores[player] -= ball_num
                self.pocketed[player].remove(ball_num)
            return True
        
        elif last_action["type"] == "miss":
            self.current_player = "Player 2" if self.current_player == "Player 1" else "Player 1"
            return True
        
        return False
    
    def reset_standings(self):
        """Reset the match standings."""
        self.games_won = {"Player 1": 0, "Player 2": 0}
    
    def calculate_balls_needed(self, player: str) -> str:
        """Calculate how many balls a player needs to win."""
        current_score = self.scores[player]
        points_needed = self.WIN_SCORE - current_score
        
        if points_needed <= 0:
            return "Won!"
        
        available_balls = [i for i in range(1, 16) if self.balls[i] is None]
        
        if not available_balls:
            return "No balls left"
        
        # Calculate minimum balls needed
        balls_needed = []
        remaining_points = points_needed
        
        for ball in sorted(available_balls):
            balls_needed.append(ball)
            remaining_points -= ball
            if remaining_points <= 0:
                break
        
        if remaining_points > 0:
            return f"Impossible ({len(available_balls)} balls left)"
        
        return f"{len(balls_needed)} ball{'s' if len(balls_needed) > 1 else ''}"


class BallButton(tk.Canvas):
    """Custom circular pool ball widget with realistic design and smooth animations."""
    
    def __init__(self, parent, ball_number: int, **kwargs):
        self.ball_number = ball_number
        self.is_pocketed = False
        self.size = 50  # Ball diameter
        self.scale = 1.0
        self.glow_intensity = 0.0
        self.animation_running = False
        
        # Get ball color and properties
        ball_colors = {
            1: BallColor.YELLOW, 2: BallColor.BLUE, 3: BallColor.RED,
            4: BallColor.PURPLE, 5: BallColor.ORANGE, 6: BallColor.GREEN,
            7: BallColor.MAROON, 8: BallColor.BLACK, 9: BallColor.YELLOW,
            10: BallColor.BLUE, 11: BallColor.RED, 12: BallColor.PURPLE,
            13: BallColor.ORANGE, 14: BallColor.GREEN, 15: BallColor.MAROON
        }
        
        self.color = ball_colors[ball_number]
        self.is_solid = ball_number <= 8
        
        # Create canvas for circular ball with table felt background
        super().__init__(
            parent,
            width=self.size,
            height=self.size,
            bg="#1B5E20",  # Match table felt color
            highlightthickness=0,
            relief="flat",
            cursor="hand2",
            bd=0,  # Remove any border
            **kwargs
        )
        
        # Draw the ball
        self.draw_ball()
        
        # Add hover effect
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
    
    def draw_ball(self):
        """Draw the pool ball with realistic appearance on table felt."""
        # Clear canvas
        self.delete("all")
        
        # Draw subtle felt texture around ball area
        self.draw_felt_texture()
        
        # Calculate colors
        if self.is_solid:
            bg_color = self.color.value
            fg_color = "#000000" if self.color in [BallColor.YELLOW, BallColor.ORANGE] else "#FFFFFF"
        else:
            # Striped balls - white background with colored stripes
            bg_color = "#FFFFFF"
            fg_color = self.color.value
        
        # Draw main ball circle
        if self.is_pocketed:
            # Pocketed ball - grayed out
            ball_color = "#2E2E2E"
            text_color = "#888888"
        else:
            ball_color = bg_color
            text_color = fg_color
        
        # Create ball circle with realistic 3D effect and animations
        base_radius = self.size // 2
        radius = int(base_radius * self.scale)
        center_x, center_y = self.size // 2, self.size // 2
        
        # Add subtle shadow under ball to make it sit on felt
        if not self.is_pocketed:
            shadow_color = "#0A3D14"  # Dark green shadow
            shadow_radius = radius - 2
            shadow_offset_x = 2
            shadow_offset_y = 3
            
            self.create_oval(
                center_x - shadow_radius + shadow_offset_x, 
                center_y - shadow_radius + shadow_offset_y,
                center_x + shadow_radius + shadow_offset_x, 
                center_y + shadow_radius + shadow_offset_y,
                fill=shadow_color, outline="", width=0, tags="shadow"
            )
        
        # Add glow effect when hovered (only if intensity is significant)
        if self.glow_intensity > 0.05 and not self.is_pocketed:
            glow_radius = radius + int(self.glow_intensity * 8)
            glow_alpha = int(self.glow_intensity * 120)  # Increased intensity
            
            # Create multiple glow layers with proper alpha
            for i in range(3):
                layer_radius = glow_radius - i * 2
                layer_alpha = max(5, glow_alpha - i * 40)
                
                # Ensure minimum visibility threshold
                if layer_alpha > 8:
                    layer_color = f"#{layer_alpha:02x}{layer_alpha:02x}{255:02x}"
                    
                    self.create_oval(
                        center_x - layer_radius, center_y - layer_radius,
                        center_x + layer_radius, center_y + layer_radius,
                        fill=layer_color, outline="", width=0
                    )
        
        # Add multiple shadow layers for depth
        shadow_offsets = [3, 2, 1]
        shadow_colors = ["#000000", "#1A1A1A", "#333333"]
        
        for i, (offset, color) in enumerate(zip(shadow_offsets, shadow_colors)):
            self.create_oval(
                center_x - radius + offset, center_y - radius + offset,
                center_x + radius - 2 + offset, center_y + radius - 2 + offset,
                fill=color, outline="", width=0
            )
        
        # Main ball circle with gradient effect
        self.create_oval(
            center_x - radius + 2, center_y - radius + 2,
            center_x + radius - 2, center_y + radius - 2,
            fill=ball_color, outline="#000000", width=2
        )
        
        # Add realistic highlights and shadows
        if not self.is_pocketed:
            # Primary highlight (large, soft)
            highlight_radius = radius - 6
            self.create_oval(
                center_x - highlight_radius, center_y - highlight_radius,
                center_x + highlight_radius - 6, center_y + highlight_radius - 6,
                fill="", outline="#FFFFFF", width=2
            )
            
            # Secondary highlight (smaller, brighter)
            small_highlight_radius = radius - 12
            self.create_oval(
                center_x - small_highlight_radius, center_y - small_highlight_radius,
                center_x + small_highlight_radius - 8, center_y + small_highlight_radius - 8,
                fill="", outline="#FFFFFF", width=1
            )
            
            # Add subtle inner shadow for depth
            shadow_radius = radius - 4
            self.create_oval(
                center_x - shadow_radius + 1, center_y - shadow_radius + 1,
                center_x + shadow_radius - 1, center_y + shadow_radius - 1,
                fill="", outline="#000000", width=1
            )
        
        # Add ball number with improved clarity
        font_size = 12 if self.ball_number < 10 else 10
        
        # Enhanced text rendering for better clarity
        if not self.is_pocketed:
            # Text outline for better contrast
            outline_color = "#000000" if text_color == "#FFFFFF" else "#FFFFFF"
            
            # Create text outline for better visibility
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if dx != 0 or dy != 0:
                        self.create_text(
                            center_x + dx, center_y + dy,
                            text=str(self.ball_number),
                            fill=outline_color,
                            font=("Arial", font_size, "bold")
                        )
            
            # Main text
            self.create_text(
                center_x, center_y,
                text=str(self.ball_number),
                fill=text_color,
                font=("Arial", font_size, "bold")
            )
        else:
            # Pocketed ball - simple text without effects
            self.create_text(
                center_x, center_y,
                text=str(self.ball_number),
                fill=text_color,
                font=("Arial", font_size, "bold")
            )
        
        # Add stripe pattern for striped balls (9-15)
        if not self.is_solid and not self.is_pocketed:
            self.draw_stripes()
        
        # Re-draw text on top of stripes for better visibility
        if not self.is_solid and not self.is_pocketed:
            # Re-draw text with outline for striped balls
            outline_color = "#000000" if text_color == "#FFFFFF" else "#FFFFFF"
            
            # Create text outline for better visibility
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if dx != 0 or dy != 0:
                        self.create_text(
                            center_x + dx, center_y + dy,
                            text=str(self.ball_number),
                            fill=outline_color,
                            font=("Arial", font_size, "bold")
                        )
            
            # Main text
            self.create_text(
                center_x, center_y,
                text=str(self.ball_number),
                fill=text_color,
                font=("Arial", font_size, "bold")
            )
    
    def draw_stripes(self):
        """Draw realistic stripe pattern for striped balls."""
        radius = self.size // 2
        center_x, center_y = radius, radius
        
        # Draw horizontal stripes with realistic spacing
        stripe_color = self.color.value
        stripe_width = 4
        
        # Create multiple stripe layers for depth
        stripe_positions = [-2, -1, 0, 1, 2]
        
        for i, pos in enumerate(stripe_positions):
            y_offset = pos * 5
            
            # Main stripe
            self.create_line(
                center_x - radius + 6, center_y + y_offset,
                center_x + radius - 6, center_y + y_offset,
                fill=stripe_color, width=stripe_width
            )
            
            # Add subtle shadow to stripes for depth
            self.create_line(
                center_x - radius + 6, center_y + y_offset + 1,
                center_x + radius - 6, center_y + y_offset + 1,
                fill="#000000", width=1
            )
            
            # Add highlight to stripes
            self.create_line(
                center_x - radius + 6, center_y + y_offset - 1,
                center_x + radius - 6, center_y + y_offset - 1,
                fill="#FFFFFF", width=1
            )
    
    def animate_hover(self, target_scale=1.1, target_glow=0.3, duration=200):
        """Animate smooth hover effect with scaling and glow."""
        if self.is_pocketed:
            return
        
        # Stop any running animation
        if hasattr(self, 'animation_after_id'):
            self.after_cancel(self.animation_after_id)
        
        self.animation_running = True
        start_scale = self.scale
        start_glow = self.glow_intensity
        steps = 10
        step_time = duration // steps
        
        def animate_step(step):
            if step >= steps:
                self.animation_running = False
                # Ensure final values are set exactly
                self.scale = target_scale
                self.glow_intensity = target_glow
                self.draw_ball()
                return
            
            progress = step / steps
            # Smooth easing function
            ease_progress = 1 - (1 - progress) ** 3
            
            self.scale = start_scale + (target_scale - start_scale) * ease_progress
            self.glow_intensity = start_glow + (target_glow - start_glow) * ease_progress
            self.draw_ball()
            
            if step < steps - 1:
                self.animation_after_id = self.after(step_time, lambda: animate_step(step + 1))
            else:
                self.animation_running = False
                # Ensure final values are set exactly
                self.scale = target_scale
                self.glow_intensity = target_glow
                self.draw_ball()
        
        animate_step(0)
    
    def animate_click(self, duration=150):
        """Animate click effect with quick scale pulse."""
        if self.is_pocketed:
            return
        
        # Stop any running hover animation
        if hasattr(self, 'animation_after_id'):
            self.after_cancel(self.animation_after_id)
        
        self.animation_running = True
        original_scale = self.scale
        original_glow = self.glow_intensity
        steps = 8
        step_time = duration // steps
        
        def animate_step(step):
            if step >= steps:
                self.animation_running = False
                # Restore original values
                self.scale = original_scale
                self.glow_intensity = original_glow
                self.draw_ball()
                return
            
            progress = step / steps
            if progress < 0.5:
                # Scale down
                scale_factor = 1 - (progress * 2) * 0.15
            else:
                # Scale back up
                scale_factor = 0.85 + ((progress - 0.5) * 2) * 0.15
            
            self.scale = original_scale * scale_factor
            self.draw_ball()
            
            if step < steps - 1:
                self.click_after_id = self.after(step_time, lambda: animate_step(step + 1))
            else:
                self.animation_running = False
                # Restore original values
                self.scale = original_scale
                self.glow_intensity = original_glow
                self.draw_ball()
        
        animate_step(0)
    
    def draw_felt_texture(self):
        """Draw subtle felt texture around the ball area."""
        # Add a few subtle texture dots to blend with table
        felt_color = "#0D4A1A"  # Slightly darker green for texture
        
        # Create random-looking but consistent texture pattern
        for i in range(0, self.size, 8):
            for j in range(0, self.size, 8):
                # Only draw texture outside the ball area
                center_x, center_y = self.size // 2, self.size // 2
                distance = ((i - center_x) ** 2 + (j - center_y) ** 2) ** 0.5
                
                if distance > (self.size // 2 - 5):  # Outside ball area
                    # Create subtle texture dots
                    if (i + j) % 16 == 0:  # Sparse pattern
                        self.create_oval(i, j, i+1, j+1, fill=felt_color, outline="", tags="felt")
    
    def force_reset_glow(self):
        """Force reset glow effect to ensure it's completely off."""
        if not self.is_pocketed and self.glow_intensity > 0.05:
            self.glow_intensity = 0.0
            self.scale = 1.0
            self.draw_ball()
    
    def on_enter(self, event):
        """Handle mouse enter event."""
        if not self.is_pocketed:
            self.config(cursor="hand2")
            self.animate_hover(1.15, 0.4)
    
    def on_leave(self, event):
        """Handle mouse leave event."""
        if not self.is_pocketed:
            self.config(cursor="arrow")
            # Force immediate reset if animation is taking too long
            self.animate_hover(1.0, 0.0, duration=150)
            # Also set a backup reset
            self.after(200, self.force_reset_glow)
    
    def on_click(self, event):
        """Handle ball click."""
        if not self.is_pocketed:
            self.animate_click()
            # Trigger the command if provided
            if hasattr(self, 'command') and self.command:
                self.command()
    
    def set_pocketed(self, pocketed: bool):
        """Set the ball as pocketed or not."""
        self.is_pocketed = pocketed
        self.draw_ball()
        
        if pocketed:
            self.config(cursor="arrow")
        else:
            self.config(cursor="hand2")
    
    def set_command(self, command):
        """Set the click command."""
        self.command = command


class Pool61App:
    """Main application class for the Pool 61 scorekeeper."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎱 Pool 61 Scorekeeper")
        self.root.geometry("500x810")
        self.root.configure(bg="#0A0A0A")  # Darker background
        self.root.resizable(False, False)  # Fixed size like the web version
        
        # Initialize game
        self.game = Pool61Game()
        self.player_names = {"Player 1": "Player 1", "Player 2": "Player 2"}
        
        # Animation variables
        self.pulse_alpha = 0.0
        self.pulse_direction = 1
        self.particles = []
        self.particle_time = 0
        
        # Create UI
        self.create_widgets()
        self.create_background_effects()
        self.update_display()
        
        # Start animations
        self.start_animations()
        
        # Update table background after widgets are rendered
        self.root.after(100, self.refresh_table_background)
    
    def create_widgets(self):
        """Create all UI widgets matching the web design."""
        # Main container with modern styling
        main_frame = tk.Frame(self.root, bg="#0F0F0F", relief="flat", bd=0)
        main_frame.pack(fill="both", expand=True, padx=8, pady=8)
        
        # Player names frame with gradient-like styling
        names_frame = tk.Frame(main_frame, bg="#1A1A1A", relief="flat", bd=1, 
                              highlightbackground="#333333", highlightthickness=1)
        names_frame.pack(fill="x", pady=(0, 12))
        
        # Player 1 name with enhanced styling
        tk.Label(names_frame, text="NAME 1:", bg="#1A1A1A", fg="#00DDFF", 
                font=("Arial", 10, "bold")).pack(side="left", padx=(12, 5))
        self.p1_name_var = tk.StringVar(value=self.player_names["Player 1"])
        self.p1_name_entry = tk.Entry(names_frame, textvariable=self.p1_name_var, width=12,
                                     bg="#2A2A2A", fg="#FFFFFF", 
                                     font=("Arial", 10, "bold"), relief="flat", bd=1)
        self.p1_name_entry.pack(side="left", padx=5)
        
        # Player 2 name with enhanced styling
        tk.Label(names_frame, text="NAME 2:", bg="#1A1A1A", fg="#FF00DD", 
                font=("Arial", 10, "bold")).pack(side="left", padx=(20, 5))
        self.p2_name_var = tk.StringVar(value=self.player_names["Player 2"])
        self.p2_name_entry = tk.Entry(names_frame, textvariable=self.p2_name_var, width=12,
                                     bg="#2A2A2A", fg="#FFFFFF", 
                                     font=("Arial", 10, "bold"), relief="flat", bd=1)
        self.p2_name_entry.pack(side="left", padx=5)
        
        # Match record frame - matching web design
        record_frame = tk.Frame(main_frame, bg="#2A2A2A", relief="flat", bd=0)
        record_frame.pack(fill="x", pady=(0, 10))
        
        tk.Label(record_frame, text="MATCH RECORD", font=("Arial", 12, "bold"), 
                bg="#2A2A2A", fg="#E0E0E0").pack(pady=5)
        
        # Record content frame
        record_content = tk.Frame(record_frame, bg="#2A2A2A")
        record_content.pack(fill="x", padx=20, pady=(0, 5))
        
        # Player 1 record
        p1_record = tk.Frame(record_content, bg="#2A2A2A")
        p1_record.pack(side="left", expand=True)
        
        self.p1_record_name = tk.Label(p1_record, text="PLAYER 1", font=("Arial", 10, "bold"), 
                                      bg="#2A2A2A", fg="#00FFFF")
        self.p1_record_name.pack()
        
        self.p1_record_value = tk.Label(p1_record, text="0", font=("Arial", 18, "bold"), 
                                       bg="#2A2A2A", fg="#FFFFFF")
        self.p1_record_value.pack()
        
        # Divider
        tk.Label(record_content, text="|", font=("Arial", 18, "bold"), 
                bg="#2A2A2A", fg="#888888").pack(side="left", padx=20)
        
        # Player 2 record
        p2_record = tk.Frame(record_content, bg="#2A2A2A")
        p2_record.pack(side="right", expand=True)
        
        self.p2_record_name = tk.Label(p2_record, text="PLAYER 2", font=("Arial", 10, "bold"), 
                                      bg="#2A2A2A", fg="#FF00FF")
        self.p2_record_name.pack()
        
        self.p2_record_value = tk.Label(p2_record, text="0", font=("Arial", 18, "bold"), 
                                       bg="#2A2A2A", fg="#FFFFFF")
        self.p2_record_value.pack()
        
        # Player stats frame - matching web design
        stats_frame = tk.Frame(main_frame, bg="#1E1E1E", relief="flat", bd=0)
        stats_frame.pack(fill="x", pady=(0, 10))
        
        # Player 1 stats
        p1_frame = tk.Frame(stats_frame, bg="#1E1E1E")
        p1_frame.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        
        # Player 1 score box
        p1_score_box = tk.Frame(p1_frame, bg="#1A1A1A", relief="flat", bd=0)
        p1_score_box.pack(fill="x", pady=(0, 12))
        
        tk.Label(p1_score_box, text="SCORE", font=("Arial", 10, "bold"), 
                bg="#1A1A1A", fg="#E0E0E0").pack(anchor="w", padx=10, pady=(10, 4))
        self.p1_score_label = tk.Label(p1_score_box, text="0 pts", font=("Arial", 14, "bold"), 
                                      bg="#1A1A1A", fg="#FFFFFF")
        self.p1_score_label.pack(anchor="w", padx=10, pady=(0, 10))
        
        # Player 1 strategy box
        p1_strategy_box = tk.Frame(p1_frame, bg="#1A1A1A", relief="flat", bd=0)
        p1_strategy_box.pack(fill="x")
        
        tk.Label(p1_strategy_box, text="BALLS TO WIN", font=("Arial", 10, "bold"), 
                bg="#1A1A1A", fg="#E0E0E0").pack(anchor="w", padx=10, pady=(10, 4))
        self.p1_needed_label = tk.Label(p1_strategy_box, text="15 balls", font=("Arial", 12), 
                                       bg="#1A1A1A", fg="#E0E0E0")
        self.p1_needed_label.pack(anchor="w", padx=10, pady=(0, 10))
        
        # Separator
        separator = tk.Frame(stats_frame, bg="#444444", width=2)
        separator.pack(side="left", fill="y", padx=15, pady=15)
        
        # Player 2 stats
        p2_frame = tk.Frame(stats_frame, bg="#1E1E1E")
        p2_frame.pack(side="right", fill="both", expand=True, padx=15, pady=15)
        
        # Player 2 score box
        p2_score_box = tk.Frame(p2_frame, bg="#1A1A1A", relief="flat", bd=0)
        p2_score_box.pack(fill="x", pady=(0, 12))
        
        tk.Label(p2_score_box, text="SCORE", font=("Arial", 10, "bold"), 
                bg="#1A1A1A", fg="#E0E0E0").pack(anchor="w", padx=10, pady=(10, 4))
        self.p2_score_label = tk.Label(p2_score_box, text="0 pts", font=("Arial", 14, "bold"), 
                                      bg="#1A1A1A", fg="#FFFFFF")
        self.p2_score_label.pack(anchor="w", padx=10, pady=(0, 10))
        
        # Player 2 strategy box
        p2_strategy_box = tk.Frame(p2_frame, bg="#1A1A1A", relief="flat", bd=0)
        p2_strategy_box.pack(fill="x")
        
        tk.Label(p2_strategy_box, text="BALLS TO WIN", font=("Arial", 10, "bold"), 
                bg="#1A1A1A", fg="#E0E0E0").pack(anchor="w", padx=10, pady=(10, 4))
        self.p2_needed_label = tk.Label(p2_strategy_box, text="15 balls", font=("Arial", 12), 
                                       bg="#1A1A1A", fg="#E0E0E0")
        self.p2_needed_label.pack(anchor="w", padx=10, pady=(0, 10))
        
        # Turn indicator - matching web design
        self.turn_label = tk.Label(
            main_frame,
            text="PLAYER 1'S TURN",
            font=("Arial", 12, "bold"),
            bg="#2A2A2A",
            fg="#E0E0E0",
            relief="flat",
            bd=0
        )
        self.turn_label.pack(fill="x", pady=(0, 10))
        
        # Pool table frame with realistic felt background
        table_outer_frame = tk.Frame(main_frame, bg="#8B4513", relief="raised", bd=3)  # Wood frame
        table_outer_frame.pack(fill="x", pady=(0, 10), padx=5)
        
        # Create canvas for pool table felt
        self.balls_canvas = tk.Canvas(table_outer_frame, height=200, bg="#1B5E20", 
                                     relief="flat", bd=0, highlightthickness=0)
        self.balls_canvas.pack(fill="x", padx=8, pady=8)
        
        # Draw realistic pool table background
        self.draw_table_background()
        
        # Create ball buttons positioned on the table
        self.ball_buttons = {}
        for i in range(1, 16):
            row = (i - 1) // 5
            col = (i - 1) % 5
            
            # Calculate position on canvas with proper spacing
            x = 35 + col * 65  # Horizontal spacing
            y = 35 + row * 55  # Vertical spacing
            
            ball_btn = BallButton(self.balls_canvas, i)
            ball_btn.set_command(lambda x=i: self.on_ball_click(x))
            ball_btn.place(x=x, y=y)
            self.ball_buttons[i] = ball_btn
        
        # Control buttons frame - matching web design
        controls_frame = tk.Frame(main_frame, bg="#121212")
        controls_frame.pack(fill="x", pady=(0, 10))
        
        # Control buttons - using grid for better layout
        self.undo_btn = tk.Button(
            controls_frame,
            text="UNDO",
            command=self.undo,
            bg="#2A2A2A",
            fg="#E0E0E0",
            font=("Arial", 9, "bold"),
            relief="flat",
            bd=1,
            cursor="hand2",
            width=12,
            height=2
        )
        self.undo_btn.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
        
        self.miss_btn = tk.Button(
            controls_frame,
            text="MISS / END TURN",
            command=self.end_turn,
            bg="#2A2A2A",
            fg="#E0E0E0",
            font=("Arial", 9, "bold"),
            relief="flat",
            bd=1,
            cursor="hand2",
            width=15,
            height=2
        )
        self.miss_btn.grid(row=0, column=1, padx=2, pady=2, sticky="ew")
        
        self.reset_btn = tk.Button(
            controls_frame,
            text="RESET RACK",
            command=self.reset_rack,
            bg="#2A2A2A",
            fg="#E0E0E0",
            font=("Arial", 9, "bold"),
            relief="flat",
            bd=1,
            cursor="hand2",
            width=12,
            height=2
        )
        self.reset_btn.grid(row=0, column=2, padx=2, pady=2, sticky="ew")
        
        self.reset_standings_btn = tk.Button(
            controls_frame,
            text="RESET STANDINGS",
            command=self.reset_standings,
            bg="#2A2A2A",
            fg="#E0E0E0",
            font=("Arial", 9, "bold"),
            relief="flat",
            bd=1,
            cursor="hand2",
            width=15,
            height=2
        )
        self.reset_standings_btn.grid(row=0, column=3, padx=2, pady=2, sticky="ew")
        
        # Configure grid weights for proper spacing
        controls_frame.grid_columnconfigure(0, weight=1)
        controls_frame.grid_columnconfigure(1, weight=1)
        controls_frame.grid_columnconfigure(2, weight=1)
        controls_frame.grid_columnconfigure(3, weight=1)
        
        # Add enhanced hover effects to control buttons
        for btn in [self.undo_btn, self.miss_btn, self.reset_btn, self.reset_standings_btn]:
            btn.bind("<Enter>", lambda e, b=btn: self.animate_button_hover(b, True))
            btn.bind("<Leave>", lambda e, b=btn: self.animate_button_hover(b, False))
            btn.bind("<Button-1>", lambda e, b=btn: self.animate_button_click(b))
        
        # Pocketed balls frame - matching web design
        pocketed_frame = tk.Frame(main_frame, bg="#1E1E1E", relief="flat", bd=0)
        pocketed_frame.pack(fill="x", pady=(0, 10))
        
        # Player 1 pocketed balls
        p1_pocketed_frame = tk.Frame(pocketed_frame, bg="#1E1E1E")
        p1_pocketed_frame.pack(fill="x", padx=5, pady=(5, 2))
        
        tk.Label(p1_pocketed_frame, text="PLAYER 1 BALLS:", font=("Arial", 10, "bold"), 
                bg="#1E1E1E", fg="#00FFFF").pack(anchor="w")
        self.p1_pocketed_canvas = tk.Canvas(p1_pocketed_frame, bg="#1E1E1E", height=35, 
                                           highlightthickness=0, relief="flat")
        self.p1_pocketed_canvas.pack(anchor="w", fill="x")
        
        # Player 2 pocketed balls
        p2_pocketed_frame = tk.Frame(pocketed_frame, bg="#1E1E1E")
        p2_pocketed_frame.pack(fill="x", padx=5, pady=(2, 5))
        
        tk.Label(p2_pocketed_frame, text="PLAYER 2 BALLS:", font=("Arial", 10, "bold"), 
                bg="#1E1E1E", fg="#FF00FF").pack(anchor="w")
        self.p2_pocketed_canvas = tk.Canvas(p2_pocketed_frame, bg="#1E1E1E", height=35, 
                                           highlightthickness=0, relief="flat")
        self.p2_pocketed_canvas.pack(anchor="w", fill="x")
        
        # Bind name change events
        self.p1_name_var.trace("w", lambda *args: self.on_name_change())
        self.p2_name_var.trace("w", lambda *args: self.on_name_change())
    
    def create_background_effects(self):
        """Create animated background effects."""
        # Create background canvas for particles
        self.bg_canvas = tk.Canvas(
            self.root,
            bg="#0A0A0A",
            highlightthickness=0,
            relief="flat"
        )
        self.bg_canvas.place(x=0, y=0, width=500, height=750)
        # Send to back
        for child in self.root.winfo_children():
            if child != self.bg_canvas:
                child.lift()
    
    def draw_table_background(self):
        """Draw a realistic pool table felt background."""
        if not hasattr(self, 'balls_canvas'):
            return
        
        canvas = self.balls_canvas
        # Get actual canvas size
        canvas.update_idletasks()
        width = max(canvas.winfo_width(), 400)  # Minimum width
        height = max(canvas.winfo_height(), 200)  # Minimum height
        
        # Clear existing background
        canvas.delete("table_bg")
        
        # Draw felt texture with subtle pattern
        felt_color = "#1B5E20"  # Dark green felt
        canvas.create_rectangle(0, 0, width, height, fill=felt_color, outline="", tags="table_bg")
        
        # Add subtle felt texture lines
        for i in range(0, width, 20):
            for j in range(0, height, 20):
                # Create subtle texture dots
                dot_color = "#0D4A1A"  # Slightly darker green
                canvas.create_oval(i, j, i+1, j+1, fill=dot_color, outline="", tags="table_bg")
        
        # Add table rail shadows for depth
        shadow_color = "#0A3D14"
        # Top shadow
        canvas.create_rectangle(0, 0, width, 5, fill=shadow_color, outline="", tags="table_bg")
        # Bottom shadow
        canvas.create_rectangle(0, height-5, width, height, fill=shadow_color, outline="", tags="table_bg")
        # Left shadow
        canvas.create_rectangle(0, 0, 5, height, fill=shadow_color, outline="", tags="table_bg")
        # Right shadow
        canvas.create_rectangle(width-5, 0, width, height, fill=shadow_color, outline="", tags="table_bg")
        
        # Add corner pockets (visual elements)
        pocket_color = "#000000"
        pocket_size = 15
        
        # Corner pockets
        corners = [(10, 10), (width-10, 10), (10, height-10), (width-10, height-10)]
        for x, y in corners:
            canvas.create_oval(x-pocket_size, y-pocket_size, x+pocket_size, y+pocket_size, 
                             fill=pocket_color, outline="#333333", width=2, tags="table_bg")
        
        # Side pockets
        side_pockets = [(width//2, 5), (width//2, height-5)]
        for x, y in side_pockets:
            canvas.create_oval(x-pocket_size, y-pocket_size//2, x+pocket_size, y+pocket_size//2, 
                             fill=pocket_color, outline="#333333", width=2, tags="table_bg")
        
        # Add subtle lighting effect
        light_color = "#2E7D32"  # Lighter green for highlights
        # Central highlight
        canvas.create_oval(width//2-50, height//2-30, width//2+50, height//2+30, 
                         fill="", outline=light_color, width=1, tags="table_bg")
        
        # Add diamond markers on rails (decorative)
        diamond_color = "#FFD700"  # Gold color
        diamond_size = 3
        
        # Top rail diamonds
        for i in range(1, 5):
            x = (width * i) // 5
            canvas.create_polygon(x, 2, x-diamond_size, 8, x, 14, x+diamond_size, 8,
                                fill=diamond_color, outline="", tags="table_bg")
        
        # Bottom rail diamonds
        for i in range(1, 5):
            x = (width * i) // 5
            y = height - 2
            canvas.create_polygon(x, y, x-diamond_size, y-6, x, y-12, x+diamond_size, y-6,
                                fill=diamond_color, outline="", tags="table_bg")
    
    def refresh_table_background(self):
        """Refresh the table background after widgets are rendered."""
        if hasattr(self, 'balls_canvas'):
            # Update canvas to actual size
            self.balls_canvas.update_idletasks()
            actual_width = self.balls_canvas.winfo_width()
            actual_height = self.balls_canvas.winfo_height()
            
            if actual_width > 1 and actual_height > 1:
                self.balls_canvas.configure(width=actual_width, height=actual_height)
                self.draw_table_background()
    
    def on_ball_click(self, ball_number: int):
        """Handle ball button click."""
        if self.game.balls[ball_number] is None and self.game.scores[self.game.current_player] < self.game.WIN_SCORE:
            if self.game.pocket_ball(ball_number):
                # Check for win
                if self.game.scores[self.game.current_player] >= self.game.WIN_SCORE:
                    winner = self.game.current_player
                    winner_name = self.player_names[winner]
                    
                    # Create celebration effect
                    self.create_celebration_effect(winner_name)
                    
                    # Show win message with delay to let celebration start
                    self.root.after(1000, lambda: messagebox.showinfo(
                        "🎉 Game Over! 🎉", 
                        f"{winner_name} wins with {self.game.scores[winner]} points!"
                    ))
                
                self.update_display()
            else:
                self.game.end_turn()
                self.update_display()
    
    def undo(self):
        """Undo the last action."""
        if self.game.undo():
            self.update_display()
    
    def end_turn(self):
        """End the current player's turn."""
        self.game.end_turn()
        self.update_display()
    
    def reset_rack(self):
        """Reset the current rack."""
        self.game.reset_rack()
        self.update_display()
    
    def reset_standings(self):
        """Reset the match standings."""
        self.game.reset_standings()
        self.update_display()
    
    def on_name_change(self):
        """Handle player name changes."""
        self.player_names["Player 1"] = self.p1_name_var.get() or "Player 1"
        self.player_names["Player 2"] = self.p2_name_var.get() or "Player 2"
        self.update_display()
    
    def draw_small_ball(self, canvas, ball_number: int, x: int, y: int, size: int = 20):
        """Draw a realistic small ball representation on canvas."""
        # Get ball color and properties
        ball_colors = {
            1: BallColor.YELLOW, 2: BallColor.BLUE, 3: BallColor.RED,
            4: BallColor.PURPLE, 5: BallColor.ORANGE, 6: BallColor.GREEN,
            7: BallColor.MAROON, 8: BallColor.BLACK, 9: BallColor.YELLOW,
            10: BallColor.BLUE, 11: BallColor.RED, 12: BallColor.PURPLE,
            13: BallColor.ORANGE, 14: BallColor.GREEN, 15: BallColor.MAROON
        }
        
        color = ball_colors[ball_number]
        is_solid = ball_number <= 8
        
        # Calculate colors
        if is_solid:
            bg_color = color.value
            fg_color = "#000000" if color in [BallColor.YELLOW, BallColor.ORANGE] else "#FFFFFF"
        else:
            # Striped balls - white background with colored stripes
            bg_color = "#FFFFFF"
            fg_color = color.value
        
        radius = size // 2
        
        # Add shadow for depth
        canvas.create_oval(
            x - radius + 1, y - radius + 1,
            x + radius + 1, y + radius + 1,
            fill="#000000", outline="", width=0
        )
        
        # Draw main ball circle
        canvas.create_oval(
            x - radius, y - radius,
            x + radius, y + radius,
            fill=bg_color, outline="#000000", width=1
        )
        
        # Add highlight for 3D effect
        highlight_radius = radius - 3
        canvas.create_oval(
            x - highlight_radius, y - highlight_radius,
            x + highlight_radius - 2, y + highlight_radius - 2,
            fill="", outline="#FFFFFF", width=1
        )
        
        # Add ball number with improved clarity
        font_size = 8 if ball_number < 10 else 7
        
        # Enhanced text rendering for small balls
        # Text outline for better contrast
        outline_color = "#000000" if fg_color == "#FFFFFF" else "#FFFFFF"
        
        # Create text outline for better visibility
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx != 0 or dy != 0:
                    canvas.create_text(
                        x + dx, y + dy,
                        text=str(ball_number),
                        fill=outline_color,
                        font=("Arial", font_size, "bold")
                    )
        
        # Main text
        canvas.create_text(
            x, y,
            text=str(ball_number),
            fill=fg_color,
            font=("Arial", font_size, "bold")
        )
        
        # Add stripe pattern for striped balls (9-15)
        if not is_solid:
            stripe_color = color.value
            stripe_width = 2
            
            for i in range(-1, 2):
                y_offset = i * 2
                # Main stripe
                canvas.create_line(
                    x - radius + 2, y + y_offset,
                    x + radius - 2, y + y_offset,
                    fill=stripe_color, width=stripe_width
                )
                
                # Stripe shadow
                canvas.create_line(
                    x - radius + 2, y + y_offset + 1,
                    x + radius - 2, y + y_offset + 1,
                    fill="#000000", width=1
                )
            
            # Re-draw text on top of stripes for better visibility
            # Text outline for better contrast
            outline_color = "#000000" if fg_color == "#FFFFFF" else "#FFFFFF"
            
            # Create text outline for better visibility
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if dx != 0 or dy != 0:
                        canvas.create_text(
                            x + dx, y + dy,
                            text=str(ball_number),
                            fill=outline_color,
                            font=("Arial", font_size, "bold")
                        )
            
            # Main text
            canvas.create_text(
                x, y,
                text=str(ball_number),
                fill=fg_color,
                font=("Arial", font_size, "bold")
            )
    
    def update_pocketed_display(self):
        """Update the pocketed balls display with small ball representations."""
        # Clear canvases
        self.p1_pocketed_canvas.delete("all")
        self.p2_pocketed_canvas.delete("all")
        
        # Draw Player 1 pocketed balls
        p1_balls = self.game.pocketed["Player 1"]
        if p1_balls:
            for i, ball_num in enumerate(p1_balls):
                x = 15 + (i * 25)  # 25px spacing between balls
                self.draw_small_ball(self.p1_pocketed_canvas, ball_num, x, 17, 20)
        else:
            # Show "None" text if no balls pocketed
            self.p1_pocketed_canvas.create_text(
                10, 17, text="None", fill="#888888", 
                font=("Arial", 9), anchor="w"
            )
        
        # Draw Player 2 pocketed balls
        p2_balls = self.game.pocketed["Player 2"]
        if p2_balls:
            for i, ball_num in enumerate(p2_balls):
                x = 15 + (i * 25)  # 25px spacing between balls
                self.draw_small_ball(self.p2_pocketed_canvas, ball_num, x, 17, 20)
        else:
            # Show "None" text if no balls pocketed
            self.p2_pocketed_canvas.create_text(
                10, 17, text="None", fill="#888888", 
                font=("Arial", 9), anchor="w"
            )
    
    def update_display(self):
        """Update all display elements matching web design."""
        # Update player names
        self.player_names["Player 1"] = self.p1_name_var.get() or "Player 1"
        self.player_names["Player 2"] = self.p2_name_var.get() or "Player 2"
        
        # Update match record
        self.p1_record_name.config(text=self.player_names["Player 1"].upper())
        self.p2_record_name.config(text=self.player_names["Player 2"].upper())
        self.p1_record_value.config(text=str(self.game.games_won["Player 1"]))
        self.p2_record_value.config(text=str(self.game.games_won["Player 2"]))
        
        # Update scores with animation
        try:
            old_p1_score = int(self.p1_score_label.cget("text").split()[0])
            old_p2_score = int(self.p2_score_label.cget("text").split()[0])
        except (ValueError, IndexError):
            old_p1_score = 0
            old_p2_score = 0
        
        new_p1_score = self.game.scores['Player 1']
        new_p2_score = self.game.scores['Player 2']
        
        if old_p1_score != new_p1_score:
            self.animate_score_change(self.p1_score_label, old_p1_score, new_p1_score)
        else:
            self.p1_score_label.config(text=f"{new_p1_score} pts")
        
        if old_p2_score != new_p2_score:
            self.animate_score_change(self.p2_score_label, old_p2_score, new_p2_score)
        else:
            self.p2_score_label.config(text=f"{new_p2_score} pts")
        
        # Update balls needed
        self.p1_needed_label.config(text=self.game.calculate_balls_needed("Player 1"))
        self.p2_needed_label.config(text=self.game.calculate_balls_needed("Player 2"))
        
        # Update turn indicator
        current_name = self.player_names[self.game.current_player]
        self.turn_label.config(text=f"{current_name.upper()}'S TURN")
        
        # Update ball buttons
        for ball_num, button in self.ball_buttons.items():
            is_pocketed = self.game.balls[ball_num] is not None
            button.set_pocketed(is_pocketed)
            
            # Disable buttons if game is over or ball is pocketed
            if is_pocketed or self.game.scores[self.game.current_player] >= self.game.WIN_SCORE:
                button.config(cursor="arrow")
            else:
                button.config(cursor="hand2")
        
        # Update undo button
        self.undo_btn.config(state="normal" if self.game.history else "disabled")
        
        # Update pocketed balls display
        self.update_pocketed_display()
    
    def start_animations(self):
        """Start enhanced animations for better user experience."""
        self.animate_turn_indicator()
        self.animate_particles()
        self.animate_background_pulse()
    
    def animate_turn_indicator(self):
        """Animate the turn indicator with a subtle glow effect."""
        if hasattr(self, 'turn_label'):
            # Create subtle pulsing effect
            self.pulse_alpha += 0.02 * self.pulse_direction
            
            if self.pulse_alpha >= 0.3:
                self.pulse_direction = -1
            elif self.pulse_alpha <= 0:
                self.pulse_direction = 1
            
            # Calculate glow color
            base_intensity = 0.7
            glow_intensity = base_intensity + self.pulse_alpha
            
            # Apply to turn indicator
            if self.game.current_player == "Player 1":
                color_value = int(255 * glow_intensity)
                glow_color = f"#{0:02x}{color_value:02x}{color_value:02x}"  # Cyan
            else:
                color_value = int(255 * glow_intensity)
                glow_color = f"#{color_value:02x}{0:02x}{color_value:02x}"  # Magenta
            
            self.turn_label.config(fg=glow_color)
        
        # Continue animation
        self.root.after(100, self.animate_turn_indicator)
    
    def animate_score_change(self, label, old_value, new_value):
        """Animate score changes with counting effect."""
        if old_value == new_value:
            return
        
        steps = 8
        step_time = 60
        
        def animate_score_step(step):
            if step >= steps:
                label.config(text=f"{new_value} pts")
                return
            
            progress = step / steps
            # Smooth easing
            ease_progress = 1 - (1 - progress) ** 3
            current_value = int(old_value + (new_value - old_value) * ease_progress)
            
            label.config(text=f"{current_value} pts")
            
            if step < steps - 1:
                self.root.after(step_time, lambda: animate_score_step(step + 1))
        
        animate_score_step(0)
    
    def create_celebration_effect(self, winner_name):
        """Create a simple celebration effect when someone wins."""
        # Flash the winner's name
        def flash_winner(count=0):
            if count < 6:  # Flash 3 times
                if count % 2 == 0:
                    self.turn_label.config(fg="#FFD700", text=f"🎉 {winner_name.upper()} WINS! 🎉")
                else:
                    self.turn_label.config(fg="#FFFFFF", text=f"🎉 {winner_name.upper()} WINS! 🎉")
                
                self.root.after(300, lambda: flash_winner(count + 1))
        
        flash_winner()
    
    def animate_particles(self):
        """Create floating particle effects in background."""
        if not hasattr(self, 'bg_canvas'):
            self.root.after(100, self.animate_particles)
            return
        
        import random
        import math
        
        # Clear old particles
        self.bg_canvas.delete("particle")
        
        # Update particle time for wave motion
        self.particle_time += 0.1
        
        # Create new particles occasionally
        if len(self.particles) < 20 and random.random() < 0.15:
            particle = {
                'x': random.randint(0, 500),
                'y': 750,
                'vx': random.uniform(-0.8, 0.8),
                'vy': random.uniform(-1.5, -0.8),
                'size': random.randint(1, 3),
                'life': random.uniform(0.8, 1.0),
                'color': random.choice(['#00DDFF', '#FF00DD', '#DDFF00', '#00FFDD'])
            }
            self.particles.append(particle)
        
        # Update and draw particles
        for particle in self.particles[:]:
            # Update position with wave motion
            particle['x'] += particle['vx'] + math.sin(self.particle_time + particle['y'] * 0.01) * 0.3
            particle['y'] += particle['vy']
            particle['life'] *= 0.995  # Fade out
            
            if particle['y'] < -10 or particle['life'] < 0.1:
                self.particles.remove(particle)
            else:
                # Draw particle with glow
                x, y = int(particle['x']), int(particle['y'])
                size = int(particle['size'] * particle['life'])
                alpha = int(particle['life'] * 80)
                
                if alpha > 0:
                    # Glow effect
                    for i in range(2):
                        glow_size = size + i + 1
                        glow_alpha = max(5, alpha - i * 30)
                        color = particle['color']
                        
                        self.bg_canvas.create_oval(
                            x - glow_size, y - glow_size,
                            x + glow_size, y + glow_size,
                            fill=color, outline="", tags="particle"
                        )
        
        # Continue animation
        self.root.after(50, self.animate_particles)
    
    def animate_background_pulse(self):
        """Create subtle background pulsing effect."""
        if not hasattr(self, 'bg_canvas'):
            self.root.after(200, self.animate_background_pulse)
            return
        
        import math
        
        # Clear old pulse
        self.bg_canvas.delete("pulse")
        
        # Create subtle pulse
        pulse_intensity = (math.sin(self.particle_time * 0.5) + 1) * 0.05
        if pulse_intensity > 0:
            alpha = int(pulse_intensity * 255)
            pulse_color = f"#{alpha:02x}{alpha:02x}{int(alpha * 1.2):02x}"
            
            self.bg_canvas.create_rectangle(
                0, 0, 500, 750,
                fill=pulse_color, outline="", tags="pulse"
            )
        
        # Continue animation
        self.root.after(200, self.animate_background_pulse)
    
    def animate_button_hover(self, button, is_entering):
        """Animate button hover with smooth color transition and glow."""
        if is_entering:
            target_bg = "#4A4A4A"
            target_fg = "#FFFFFF"
        else:
            target_bg = "#2A2A2A"
            target_fg = "#E0E0E0"
        
        # Get current colors
        current_bg = button.cget("bg")
        current_fg = button.cget("fg")
        
        steps = 6
        step_time = 25
        
        def animate_color_step(step):
            if step >= steps:
                return
            
            progress = step / steps
            # Smooth easing
            ease_progress = 1 - (1 - progress) ** 2
            
            # Interpolate background color
            r1, g1, b1 = int(current_bg[1:3], 16), int(current_bg[3:5], 16), int(current_bg[5:7], 16)
            r2, g2, b2 = int(target_bg[1:3], 16), int(target_bg[3:5], 16), int(target_bg[5:7], 16)
            
            new_r = int(r1 + (r2 - r1) * ease_progress)
            new_g = int(g1 + (g2 - g1) * ease_progress)
            new_b = int(b1 + (b2 - b1) * ease_progress)
            
            new_bg = f"#{new_r:02x}{new_g:02x}{new_b:02x}"
            
            # Interpolate foreground color
            fr1, fg1, fb1 = int(current_fg[1:3], 16), int(current_fg[3:5], 16), int(current_fg[5:7], 16)
            fr2, fg2, fb2 = int(target_fg[1:3], 16), int(target_fg[3:5], 16), int(target_fg[5:7], 16)
            
            new_fr = int(fr1 + (fr2 - fr1) * ease_progress)
            new_fg = int(fg1 + (fg2 - fg1) * ease_progress)
            new_fb = int(fb1 + (fb2 - fb1) * ease_progress)
            
            new_fg_color = f"#{new_fr:02x}{new_fg:02x}{new_fb:02x}"
            
            button.config(bg=new_bg, fg=new_fg_color)
            
            if step < steps - 1:
                self.root.after(step_time, lambda: animate_color_step(step + 1))
        
        animate_color_step(0)
    
    def animate_button_click(self, button):
        """Animate button click with flash effect."""
        original_bg = button.cget("bg")
        original_fg = button.cget("fg")
        
        # Flash effect
        button.config(bg="#5A5A5A", fg="#00FFFF")
        
        def restore_button():
            button.config(bg=original_bg, fg=original_fg)
        
        self.root.after(120, restore_button)


def main():
    """Main function to run the application."""
    root = tk.Tk()
    app = Pool61App(root)
    root.mainloop()


if __name__ == "__main__":
    main()

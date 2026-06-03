import tkinter as tk
from tkinter import messagebox
import random
from itertools import combinations


class Card:
    def __init__(self, suit, value):
        self.suit = suit
        self.value = value
        self.display_value = self._get_display_value()
    
    def _get_display_value(self):
        if self.value == 1:
            return 'A'
        elif self.value == 11:
            return 'J'
        elif self.value == 12:
            return 'Q'
        elif self.value == 13:
            return 'K'
        else:
            return str(self.value)
    
    def get_point(self):
        if self.value >= 10:
            return 0
        return self.value
    
    def __str__(self):
        return f"{self.suit}{self.display_value}"


class Deck:
    def __init__(self):
        self.cards = []
        suits = ['♠', '♥', '♦', '♣']
        for suit in suits:
            for value in range(1, 14):
                self.cards.append(Card(suit, value))
    
    def shuffle(self):
        random.shuffle(self.cards)
    
    def deal(self, num=4):
        return [self.cards.pop() for _ in range(num)]


def calculate_points(cards):
    return sum(card.get_point() for card in cards) % 10


def is_shuiyu(head, tail):
    return calculate_points(head) == 0 and calculate_points(tail) == 0


def compare_hands(player_head, player_tail, dealer_head, dealer_tail):
    player_shuiyu = is_shuiyu(player_head, player_tail)
    dealer_shuiyu = is_shuiyu(dealer_head, dealer_tail)
    
    if player_shuiyu and dealer_shuiyu:
        return 'draw'
    elif player_shuiyu:
        return 'player'
    elif dealer_shuiyu:
        return 'dealer'
    
    player_head_pt = calculate_points(player_head)
    player_tail_pt = calculate_points(player_tail)
    dealer_head_pt = calculate_points(dealer_head)
    dealer_tail_pt = calculate_points(dealer_tail)
    
    player_win_head = player_head_pt > dealer_head_pt
    player_win_tail = player_tail_pt > dealer_tail_pt
    
    if player_win_head and player_win_tail:
        return 'player'
    elif not player_win_head and not player_win_tail:
        return 'dealer'
    else:
        return 'draw'


def auto_arrange(cards):
    best_score = -1
    best_head = None
    best_tail = None
    
    for combo in combinations(cards, 2):
        head = list(combo)
        tail = [c for c in cards if c not in head]
        
        head_pt = calculate_points(head)
        tail_pt = calculate_points(tail)
        
        if is_shuiyu(head, tail):
            return head, tail
        
        if head_pt < tail_pt:
            head, tail = tail, head
            head_pt, tail_pt = tail_pt, head_pt
        
        score = head_pt * 10 + tail_pt
        if score > best_score:
            best_score = score
            best_head = head
            best_tail = tail
    
    return best_head, best_tail


class ShuiyuGame:
    def __init__(self, root):
        self.root = root
        self.root.title("广西水鱼")
        self.root.geometry("900x700")
        self.root.configure(bg='#2E7D32')
        
        self.deck = None
        self.player_cards = []
        self.dealer_cards = []
        self.selected_cards = []
        self.player_head = []
        self.player_tail = []
        self.dealer_head = []
        self.dealer_tail = []
        self.game_phase = 'start'
        
        self.create_widgets()
    
    def create_widgets(self):
        self.title_label = tk.Label(self.root, text="广西水鱼", font=('Arial', 24, 'bold'), 
                                    bg='#2E7D32', fg='white')
        self.title_label.pack(pady=10)
        
        self.dealer_frame = tk.Frame(self.root, bg='#2E7D32')
        self.dealer_frame.pack(pady=10)
        
        tk.Label(self.dealer_frame, text="庄家", font=('Arial', 14, 'bold'), 
                 bg='#2E7D32', fg='white').pack()
        
        self.dealer_cards_frame = tk.Frame(self.dealer_frame, bg='#2E7D32')
        self.dealer_cards_frame.pack()
        
        self.dealer_info = tk.Label(self.dealer_frame, text="", font=('Arial', 12),
                                    bg='#2E7D32', fg='yellow')
        self.dealer_info.pack(pady=5)
        
        self.info_label = tk.Label(self.root, text="点击开始游戏", font=('Arial', 14),
                                   bg='#2E7D32', fg='white', height=2)
        self.info_label.pack(pady=10)
        
        self.player_frame = tk.Frame(self.root, bg='#2E7D32')
        self.player_frame.pack(pady=10)
        
        tk.Label(self.player_frame, text="闲家", font=('Arial', 14, 'bold'), 
                 bg='#2E7D32', fg='white').pack()
        
        self.player_cards_frame = tk.Frame(self.player_frame, bg='#2E7D32')
        self.player_cards_frame.pack()
        
        self.player_info = tk.Label(self.player_frame, text="", font=('Arial', 12),
                                    bg='#2E7D32', fg='yellow')
        self.player_info.pack(pady=5)
        
        self.arrange_frame = tk.Frame(self.root, bg='#2E7D32')
        self.arrange_frame.pack(pady=10)
        
        tk.Label(self.arrange_frame, text="头（2张）:", font=('Arial', 12),
                 bg='#2E7D32', fg='white').grid(row=0, column=0, padx=5)
        self.head_frame = tk.Frame(self.arrange_frame, bg='#1B5E20', width=200, height=80)
        self.head_frame.grid(row=0, column=1, padx=10)
        self.head_frame.grid_propagate(False)
        
        tk.Label(self.arrange_frame, text="尾（2张）:", font=('Arial', 12),
                 bg='#2E7D32', fg='white').grid(row=1, column=0, padx=5, pady=10)
        self.tail_frame = tk.Frame(self.arrange_frame, bg='#1B5E20', width=200, height=80)
        self.tail_frame.grid(row=1, column=1, padx=10, pady=10)
        self.tail_frame.grid_propagate(False)
        
        self.points_label = tk.Label(self.arrange_frame, text="", font=('Arial', 12),
                                     bg='#2E7D32', fg='yellow')
        self.points_label.grid(row=0, column=2, rowspan=2, padx=20)
        
        self.button_frame = tk.Frame(self.root, bg='#2E7D32')
        self.button_frame.pack(pady=20)
        
        self.start_btn = tk.Button(self.button_frame, text="开始游戏", font=('Arial', 12),
                                   command=self.start_game, width=12, bg='#FF9800', fg='white')
        self.start_btn.grid(row=0, column=0, padx=10)
        
        self.confirm_btn = tk.Button(self.button_frame, text="确认组合", font=('Arial', 12),
                                     command=self.confirm_arrange, width=12, bg='#4CAF50', fg='white', state='disabled')
        self.confirm_btn.grid(row=0, column=1, padx=10)
        
        self.auto_btn = tk.Button(self.button_frame, text="自动组合", font=('Arial', 12),
                                  command=self.auto_arrange_player, width=12, bg='#2196F3', fg='white', state='disabled')
        self.auto_btn.grid(row=0, column=2, padx=10)
        
        self.result_label = tk.Label(self.root, text="", font=('Arial', 18, 'bold'),
                                     bg='#2E7D32', fg='yellow', height=2)
        self.result_label.pack(pady=10)
    
    def create_card_label(self, card, parent, clickable=False):
        colors = {'♠': 'black', '♥': 'red', '♦': 'red', '♣': 'black'}
        bg_color = '#FFF8E1' if clickable else 'white'
        
        frame = tk.Frame(parent, bg=bg_color, width=60, height=80, 
                         highlightbackground='gold' if clickable else 'gray',
                         highlightthickness=2)
        frame.pack_propagate(False)
        
        label = tk.Label(frame, text=str(card), font=('Arial', 14, 'bold'),
                         fg=colors[card.suit], bg=bg_color)
        label.pack(expand=True)
        
        if clickable:
            frame.bind('<Button-1>', lambda e: self.toggle_card_selection(card, frame))
            label.bind('<Button-1>', lambda e: self.toggle_card_selection(card, frame))
        
        return frame
    
    def toggle_card_selection(self, card, frame):
        if self.game_phase != 'arrange':
            return
        
        if card in self.selected_cards:
            self.selected_cards.remove(card)
            frame.config(bg='#FFF8E1', highlightbackground='gold')
            for child in frame.winfo_children():
                child.config(bg='#FFF8E1')
        else:
            if len(self.selected_cards) < 4:
                self.selected_cards.append(card)
                frame.config(bg='#C8E6C9', highlightbackground='green')
                for child in frame.winfo_children():
                    child.config(bg='#C8E6C9')
        
        self.update_arrange_preview()
    
    def update_arrange_preview(self):
        for widget in self.head_frame.winfo_children():
            widget.destroy()
        for widget in self.tail_frame.winfo_children():
            widget.destroy()
        
        if len(self.selected_cards) == 2:
            self.player_head = self.selected_cards.copy()
            self.player_tail = [c for c in self.player_cards if c not in self.selected_cards]
        elif len(self.selected_cards) == 4:
            self.player_head = self.selected_cards[:2]
            self.player_tail = self.selected_cards[2:]
        else:
            self.player_head = []
            self.player_tail = []
            self.points_label.config(text="")
            return
        
        for card in self.player_head:
            self.create_card_label(card, self.head_frame)
        
        for card in self.player_tail:
            self.create_card_label(card, self.tail_frame)
        
        head_pt = calculate_points(self.player_head)
        tail_pt = calculate_points(self.player_tail)
        
        if head_pt < tail_pt:
            self.points_label.config(text=f"头: {tail_pt}点\n尾: {head_pt}点\n(注意：头点数不能小于尾!)", fg='red')
        elif is_shuiyu(self.player_head, self.player_tail) or is_shuiyu(self.player_tail, self.player_head):
            self.points_label.config(text=f"🎉 水鱼！最大牌型！", fg='#FFD700')
        else:
            self.points_label.config(text=f"头: {head_pt}点\n尾: {tail_pt}点", fg='yellow')
    
    def start_game(self):
        self.deck = Deck()
        self.deck.shuffle()
        
        self.player_cards = self.deck.deal(4)
        self.dealer_cards = self.deck.deal(4)
        
        self.selected_cards = []
        self.player_head = []
        self.player_tail = []
        self.game_phase = 'arrange'
        
        self.display_player_cards()
        self.display_dealer_cards(hidden=True)
        
        self.info_label.config(text="选择2张或4张牌组合头尾（选2张为头，剩下为尾；选4张按顺序）")
        self.result_label.config(text="")
        self.dealer_info.config(text="")
        self.player_info.config(text="")
        
        self.start_btn.config(state='disabled')
        self.confirm_btn.config(state='normal')
        self.auto_btn.config(state='normal')
    
    def display_player_cards(self):
        for widget in self.player_cards_frame.winfo_children():
            widget.destroy()
        
        for card in self.player_cards:
            self.create_card_label(card, self.player_cards_frame, clickable=True)
    
    def display_dealer_cards(self, hidden=True):
        for widget in self.dealer_cards_frame.winfo_children():
            widget.destroy()
        
        if hidden:
            for _ in range(4):
                frame = tk.Frame(self.dealer_cards_frame, bg='#1565C0', width=60, height=80,
                                 highlightbackground='gray', highlightthickness=2)
                frame.pack_propagate(False)
                label = tk.Label(frame, text="?", font=('Arial', 20, 'bold'),
                                 fg='white', bg='#1565C0')
                label.pack(expand=True)
                frame.pack(side='left', padx=5)
        else:
            for card in self.dealer_cards:
                self.create_card_label(card, self.dealer_cards_frame)
    
    def auto_arrange_player(self):
        if self.game_phase != 'arrange':
            return
        
        self.selected_cards = []
        head, tail = auto_arrange(self.player_cards)
        self.player_head = head
        self.player_tail = tail
        
        for widget in self.player_cards_frame.winfo_children():
            widget.destroy()
        for card in self.player_cards:
            self.create_card_label(card, self.player_cards_frame, clickable=True)
        
        for widget in self.head_frame.winfo_children():
            widget.destroy()
        for widget in self.tail_frame.winfo_children():
            widget.destroy()
        
        for card in head:
            self.create_card_label(card, self.head_frame)
        for card in tail:
            self.create_card_label(card, self.tail_frame)
        
        head_pt = calculate_points(head)
        tail_pt = calculate_points(tail)
        
        if is_shuiyu(head, tail):
            self.points_label.config(text=f"🎉 水鱼！最大牌型！", fg='#FFD700')
        else:
            self.points_label.config(text=f"头: {head_pt}点\n尾: {tail_pt}点", fg='yellow')
    
    def confirm_arrange(self):
        if len(self.player_head) != 2 or len(self.player_tail) != 2:
            messagebox.showwarning("提示", "请先组合好头尾！")
            return
        
        head_pt = calculate_points(self.player_head)
        tail_pt = calculate_points(self.player_tail)
        
        if head_pt < tail_pt:
            self.player_head, self.player_tail = self.player_tail, self.player_head
            head_pt, tail_pt = tail_pt, head_pt
            
            for widget in self.head_frame.winfo_children():
                widget.destroy()
            for widget in self.tail_frame.winfo_children():
                widget.destroy()
            
            for card in self.player_head:
                self.create_card_label(card, self.head_frame)
            for card in self.player_tail:
                self.create_card_label(card, self.tail_frame)
            
            self.points_label.config(text=f"头: {head_pt}点\n尾: {tail_pt}点", fg='yellow')
        
        self.game_phase = 'result'
        self.show_result()
    
    def show_result(self):
        self.dealer_head, self.dealer_tail = auto_arrange(self.dealer_cards)
        self.display_dealer_cards(hidden=False)
        
        dealer_head_pt = calculate_points(self.dealer_head)
        dealer_tail_pt = calculate_points(self.dealer_tail)
        
        if is_shuiyu(self.dealer_head, self.dealer_tail):
            self.dealer_info.config(text=f"头: {dealer_head_pt}点  尾: {dealer_tail_pt}点  🎉 水鱼！")
        else:
            self.dealer_info.config(text=f"头: {dealer_head_pt}点  尾: {dealer_tail_pt}点")
        
        player_head_pt = calculate_points(self.player_head)
        player_tail_pt = calculate_points(self.player_tail)
        
        if is_shuiyu(self.player_head, self.player_tail):
            self.player_info.config(text=f"头: {player_head_pt}点  尾: {player_tail_pt}点  🎉 水鱼！")
        else:
            self.player_info.config(text=f"头: {player_head_pt}点  尾: {player_tail_pt}点")
        
        result = compare_hands(self.player_head, self.player_tail, 
                               self.dealer_head, self.dealer_tail)
        
        if result == 'player':
            self.result_label.config(text="🎉 恭喜！你赢了！", fg='#4CAF50')
        elif result == 'dealer':
            self.result_label.config(text="😢 很遗憾，庄家赢了！", fg='#F44336')
        else:
            self.result_label.config(text="🤝 平局！", fg='#FF9800')
        
        self.info_label.config(text="游戏结束，点击开始游戏再来一局")
        
        self.start_btn.config(state='normal')
        self.confirm_btn.config(state='disabled')
        self.auto_btn.config(state='disabled')


if __name__ == "__main__":
    root = tk.Tk()
    game = ShuiyuGame(root)
    root.mainloop()

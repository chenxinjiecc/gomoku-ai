# -*- coding: utf-8 -*-
"""
五子棋智能对决
- 15 x 15 标准棋盘
- 支持人机对战（启发式评分 AI）与双人对战
- 仅依赖 Python 标准库 tkinter，运行: python gomoku.py
"""
import tkinter as tk
from tkinter import messagebox

SIZE=15
CELL=38
MARGIN=28
EMPTY=0
BLACK=1
WHITE=2

DIRECTIONS=[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)]

SCORE_FIVE=100000
SCORE_OPEN_FOUR=10000
SCORE_FOUR=1000
SCORE_OPEN_THREE=1000
SCORE_THREE=100
SCORE_OPEN_TWO=100
SCORE_TWO=10
SCORE_ONE=1

class GomokuBoard:
    def __init__(self):
        self.board=[[EMPTY]*SIZE for _ in range(SIZE)]
        self.current=BLACK
        self.winner=EMPTY
        self.last_move=None

    def reset(self):
        self.board=[[EMPTY]*SIZE for _ in range(SIZE)]
        self.current=BLACK
        self.winner=EMPTY
        self.last_move=None

    def in_range(self,r,c):
        return 0<=r<SIZE and 0<=c<SIZE

    def place(self,r,c,player):
        if not self.in_range(r,c) or self.board[r][c]!=EMPTY:
            return False
        self.board[r][c]=player
        self.last_move=(r,c)
        if self.is_win(r,c,player):
            self.winner=player
        self.current=WHITE if player==BLACK else BLACK
        return True

    def is_win(self,r,c,player):
        for i in range(0,8,2):
            dr,dc=DIRECTIONS[i]
            count=1
            nr,nc=r+dr,c+dc
            while self.in_range(nr,nc) and self.board[nr][nc]==player:
                count+=1
                nr+=dr
                nc+=dc
            dr,dc=DIRECTIONS[i+1]
            nr,nc=r+dr,c+dc
            while self.in_range(nr,nc) and self.board[nr][nc]==player:
                count+=1
                nr+=dr
                nc+=dc
            if count>=5:
                return True
        return False

    def line_score(self,r,c,player,dr,dc):
        count=1
        open_end=0
        nr,nc=r+dr,c+dc
        while self.in_range(nr,nc) and self.board[nr][nc]==player:
            count+=1
            nr+=dr
            nc+=dc
        if self.in_range(nr,nc) and self.board[nr][nc]==EMPTY:
            open_end+=1

        bdr,bdc=-dr,-dc
        nr,nc=r+bdr,c+bdc
        while self.in_range(nr,nc) and self.board[nr][nc]==player:
            count+=1
            nr+=bdr
            nc+=bdc
        if self.in_range(nr,nc) and self.board[nr][nc]==EMPTY:
            open_end+=1

        if count>=5:
            return SCORE_FIVE
        if count==4:
            return SCORE_OPEN_FOUR if open_end==2 else SCORE_FOUR
        if count==3:
            return SCORE_OPEN_THREE if open_end==2 else SCORE_THREE
        if count==2:
            return SCORE_OPEN_TWO if open_end==2 else SCORE_TWO
        return SCORE_ONE

    def evaluate_point(self,r,c,player):
        total=0
        for i in range(0,8,2):
            dr,dc=DIRECTIONS[i]
            total+=self.line_score(r,c,player,dr,dc)
        return total

    def candidate_points(self):
        points=set()
        has_stone=False
        for r in range(SIZE):
            for c in range(SIZE):
                if self.board[r][c]!=EMPTY:
                    has_stone=True
                    for dr in range(-2,3):
                        for dc in range(-2,3):
                            nr,nc=r+dr,c+dc
                            if self.in_range(nr,nc) and self.board[nr][nc]==EMPTY:
                                points.add((nr,nc))
        if not has_stone:
            return [(SIZE//2,SIZE//2)]
        return list(points)

    def ai_move(self,ai_player):
        if self.winner!=EMPTY:
            return None
        human=WHITE if ai_player==BLACK else BLACK
        best=None
        best_score=-1
        for r,c in self.candidate_points():
            attack=self.evaluate_point(r,c,ai_player)
            defense=self.evaluate_point(r,c,human)
            score=attack+defense*1.1
            if score>best_score:
                best_score=score
                best=(r,c)
        if best is not None:
            self.place(best[0],best[1],ai_player)
        return best

class GomokuUI:
    def __init__(self,root):
        self.root=root
        self.root.title("五子棋智能对决")
        self.board=GomokuBoard()
        self.vs_ai=True
        self.ai_player=WHITE
        self.canvas=tk.Canvas(root,width=MARGIN*2+CELL*(SIZE-1),height=MARGIN*2+CELL*(SIZE-1),bg="#e8c88f")
        self.canvas.pack(side=tk.LEFT,padx=10,pady=10)
        self.build_panel()
        self.draw_board()
        self.canvas.bind("<Button-1>",self.on_click)

    def build_panel(self):
        panel=tk.Frame(self.root)
        panel.pack(side=tk.RIGHT,padx=10,pady=10)
        self.status=tk.Label(panel,text="黑棋回合",font=("微软雅黑",12))
        self.status.pack(pady=8)
        tk.Button(panel,text="人机对战",width=12,command=lambda:self.set_mode(True)).pack(pady=4)
        tk.Button(panel,text="双人对战",width=12,command=lambda:self.set_mode(False)).pack(pady=4)
        tk.Button(panel,text="重新开始",width=12,command=self.restart).pack(pady=4)
        tk.Label(panel,text="规则：黑白交替落子，\n先连成五子者胜。",justify=tk.LEFT,fg="#555").pack(pady=12)

    def set_mode(self,vs_ai):
        self.vs_ai=vs_ai
        self.restart()

    def restart(self):
        self.board.reset()
        self.status.config(text="黑棋回合")
        self.draw_board()

    def xy_to_rc(self,x,y):
        c=round((x-MARGIN)/CELL)
        r=round((y-MARGIN)/CELL)
        return r,c

    def draw_board(self):
        self.canvas.delete("all")
        for i in range(SIZE):
            pos=MARGIN+i*CELL
            self.canvas.create_line(MARGIN,pos,MARGIN+CELL*(SIZE-1),pos,fill="#5a4632")
            self.canvas.create_line(pos,MARGIN,pos,MARGIN+CELL*(SIZE-1),fill="#5a4632")
        for r in range(SIZE):
            for c in range(SIZE):
                if self.board.board[r][c]!=EMPTY:
                    self.draw_stone(r,c,self.board.board[r][c])
        if self.board.last_move:
            r,c=self.board.last_move
            x=MARGIN+c*CELL
            y=MARGIN+r*CELL
            color="red" if self.board.board[r][c]==BLACK else "blue"
            self.canvas.create_oval(x-4,y-4,x+4,y+4,outline=color,width=2)

    def draw_stone(self,r,c,player):
        x=MARGIN+c*CELL
        y=MARGIN+r*CELL
        fill="black" if player==BLACK else "white"
        self.canvas.create_oval(x-CELL//2+3,y-CELL//2+3,x+CELL//2-3,y+CELL//2-3,fill=fill,outline="#333")

    def on_click(self,event):
        if self.board.winner!=EMPTY:
            return
        r,c=self.xy_to_rc(event.x,event.y)
        if not self.board.in_range(r,c) or self.board.board[r][c]!=EMPTY:
            return
        player=self.board.current
        if self.vs_ai and player==self.ai_player:
            return
        self.board.place(r,c,player)
        self.draw_board()
        if self.check_end():
            return
        self.update_status()
        if self.vs_ai:
            self.root.after(300,self.ai_turn)

    def ai_turn(self):
        if self.board.winner!=EMPTY:
            return
        self.board.ai_move(self.ai_player)
        self.draw_board()
        if not self.check_end():
            self.update_status()

    def check_end(self):
        if self.board.winner!=EMPTY:
            name="黑棋" if self.board.winner==BLACK else "白棋"
            self.status.config(text=f"{name}获胜！")
            messagebox.showinfo("对局结束",f"{name}获胜！")
            return True
        if all(self.board.board[r][c]!=EMPTY for r in range(SIZE) for c in range(SIZE)):
            self.status.config(text="平局！")
            messagebox.showinfo("对局结束","平局！")
            return True
        return False

    def update_status(self):
        name="黑棋" if self.board.current==BLACK else "白棋"
        self.status.config(text=f"{name}回合")

def main():
    root=tk.Tk()
    GomokuUI(root)
    root.mainloop()

if __name__=="__main__":
    main()

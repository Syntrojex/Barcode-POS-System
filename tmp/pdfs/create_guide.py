from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
    KeepTogether, Preformatted, HRFlowable
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from pathlib import Path

OUT = Path("output/pdf/SwitchYard_Assembly_Project_Viva_Guide.pdf")
OUT.parent.mkdir(parents=True, exist_ok=True)
Path("tmp/pdfs").mkdir(parents=True, exist_ok=True)

NAVY = HexColor("#17324D")
BLUE = HexColor("#245B83")
TEAL = HexColor("#138A8A")
PALE = HexColor("#EAF2F7")
INK = HexColor("#24313B")
MUTED = HexColor("#586875")
GOLD = HexColor("#F2B84B")
RED = HexColor("#A43A3A")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=29, leading=34, alignment=TA_CENTER, textColor=NAVY, spaceAfter=14))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontSize=13, leading=19,
    alignment=TA_CENTER, textColor=MUTED))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold",
    fontSize=19, leading=23, textColor=NAVY, spaceBefore=8, spaceAfter=10, keepWithNext=True))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=13, leading=16, textColor=BLUE, spaceBefore=9, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontSize=9.5, leading=14,
    textColor=INK, spaceAfter=6))
styles.add(ParagraphStyle(name="Smallx", parent=styles["BodyText"], fontSize=8, leading=11,
    textColor=MUTED, spaceAfter=4))
styles.add(ParagraphStyle(name="Bulletx", parent=styles["BodyText"], fontSize=9.2, leading=13.2,
    leftIndent=14, firstLineIndent=-8, bulletIndent=2, textColor=INK, spaceAfter=4))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontSize=9.4, leading=14,
    textColor=NAVY, backColor=PALE, borderColor=HexColor("#B8D0DF"), borderWidth=.6,
    borderPadding=8, spaceBefore=5, spaceAfter=9))
styles.add(ParagraphStyle(name="Codex", parent=styles["Code"], fontName="Courier",
    fontSize=8.2, leading=11, textColor=HexColor("#203344"), backColor=HexColor("#F2F5F7"),
    borderColor=HexColor("#D8E1E7"), borderWidth=.4, borderPadding=7, spaceBefore=4, spaceAfter=8))
styles.add(ParagraphStyle(name="Qx", parent=styles["BodyText"], fontSize=9.3, leading=13.2,
    textColor=INK, spaceAfter=3))

story = []
def P(text, style="Bodyx"): story.append(Paragraph(text, styles[style]))
def H1(text): P(text, "H1x")
def H2(text): P(text, "H2x")
def B(text): story.append(Paragraph(text, styles["Bulletx"], bulletText="•"))
def Code(text): story.append(Preformatted(text.strip("\n"), styles["Codex"]))
def gap(n=5): story.append(Spacer(1,n))
def table(rows, widths=None, header=True, font=8.2):
    converted=[]
    for ri,row in enumerate(rows):
        converted.append([Paragraph(str(v), ParagraphStyle(
            name=f"cell{ri}{len(converted)}", parent=styles["BodyText"],
            fontSize=font, leading=font+2.5, textColor=colors.white if header and ri==0 else INK,
            fontName="Helvetica-Bold" if header and ri==0 else "Helvetica")) for v in row])
    t=Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds=[("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),6),
          ("RIGHTPADDING",(0,0),(-1,-1),6),("TOPPADDING",(0,0),(-1,-1),5),
          ("BOTTOMPADDING",(0,0),(-1,-1),5),("GRID",(0,0),(-1,-1),.35,HexColor("#D5DEE4"))]
    if header: cmds += [("BACKGROUND",(0,0),(-1,0),NAVY)]
    for i in range(1 if header else 0,len(rows)):
        if i%2==0: cmds.append(("BACKGROUND",(0,i),(-1,i),HexColor("#F3F7F9")))
    t.setStyle(TableStyle(cmds)); story.append(t); gap(7)

def page(): pass

# Cover
gap(70)
P("SWITCHYARD", "CoverTitle")
P("8086 Assembly Project: Complete Explanation & Viva Prep", "CoverSub")
gap(20)
HRFlowable(width="55%", thickness=2, color=TEAL, hAlign="CENTER")
gap(24)
P("<b>Made for a beginner-friendly project demonstration</b>", "CoverSub")
gap(10)
P("A guided tour of the supplied 8086 DOS .COM program: how the game works, how its data is organized, what the main procedures do, and how to explain the important assembly ideas clearly.", "CoverSub")
gap(50)
table([
 ["Project fact","What the supplied files describe"],
 ["Platform","16-bit 8086 real mode, DOS .COM, NASM flat-binary syntax"],
 ["Display","80 x 25 colour text mode, direct colour video memory"],
 ["Game","Route destination-marked trains through four switches to stations A-D"],
 ["Modes","Single player and two-player co-op"],
 ["Viva focus","Explain the design and reasoning; do not memorize isolated opcodes"],
], [1.35*inch,4.95*inch], font=9)
gap(35)
P("Prepared from the supplied project brief and 11.asm.txt source file. The brief sets the expected behavior; this guide describes the implementation visible in the submitted source.", "Smallx")
story.append(PageBreak())

# Fast prep
H1("1. Start here: the 60-second explanation")
P("“SwitchYard is a small real-mode DOS game written for the 8086. It displays a fixed rail network and lets one player, or two co-op players, change four switches. Trains spawn at two entrances with a randomly selected reachable destination letter. On each timer tick the program updates spawning and movement. Trains move one track cell when their own movement interval expires. A two-phase movement pass checks that a target cell was empty at the start of the update and that no other train claimed it, which prevents two trains entering one cell together. A correct station adds a point; a wrong station adds a mistake. The game speeds up once at a mode-dependent score, then ends at the win score, five mistakes, or Escape. Interrupt handlers collect timer ticks and key presses, while the main program handles game logic and drawing.”", "Callout")
H2("The mental picture")
B("<b>Hardware interrupts</b> report timer ticks and keyboard scan codes.")
B("<b>Main loop</b> consumes keys, notices new ticks, and advances the game.")
B("<b>Game state</b> is stored in byte arrays: switch states, train slots, occupancy, score, and mistakes.")
B("<b>Track table</b> describes every cell and the cell reached next.")
B("<b>Renderer</b> redraws the track, branches, trains, counters, and switch panel.")
H2("What to say if asked what you personally understand")
P("Explain one complete event: a key is pressed, INT 9 queues its scan code, kb_game maps it to a switch, the state byte toggles, and draw_dynamic shows the changed branch. Then explain one train move: the timer changes ticks, game_update calls movement, the target cell is checked and reserved, the move is committed, and a station updates score or mistakes.")
H2("Requirement snapshot")
table([
 ["Brief requirement","Where/how the source implements it"],
 ["Track and four switches","Cell table and switch states; draw_track/draw_branches/draw_panel"],
 ["At least five trains","MAXT = 8 active train slots"],
 ["Safe movement","move_trains has decision and commit phases, plus occ and claim tables"],
 ["Random trains and destinations","rand, spawn_train, entrance reachability masks"],
 ["Score, errors, timer","score/mistakes; get_time and draw_hud"],
 ["One-time speed-up","check_state calls apply_speedup at 6 or 12 correct deliveries"],
 ["Modes, win/loss, replay","show_menu, reset_game, end_screen, and main program flow"],
 ["Restore DOS interrupts","unhook_keyboard and unhook_timer before exit"],
], [2.0*inch,4.3*inch], font=7.8)
page()

# foundations
H1("2. Assembly foundations for this program")
H2("What “8086 real mode DOS .COM” means")
P("The target is the original 16-bit x86 programming model. DOS loads a .COM file as a compact program image in one segment, with execution beginning at offset 0100h. That is why the source uses <font name='Courier'>[bits 16]</font> and <font name='Courier'>[org 0x100]</font>. <font name='Courier'>cpu 8086</font> asks NASM to reject instructions newer than the 8086. A .COM image has no modern executable sections or operating-system APIs; it uses DOS/BIOS interrupts and direct hardware conventions.")
H2("Numbers, registers, and memory operands")
table([
 ["Notation","Meaning in this source"],
 ["0xB800 / B800h","Hexadecimal segment address of colour text video memory."],
 ["AL, AH","Low and high 8-bit halves of AX. AL often carries a character, cell index, scan code, or small number; AH often carries an attribute or BIOS function."],
 ["AX, BX, CX, DX","16-bit general registers. Their halves can be used separately. BX often indexes arrays; CX is used as a count; DX carries row/column or arithmetic."],
 ["SI, DI","Source/destination index registers. SI walks strings and tables; DI is often an array index or destination for STOS."],
 ["CS, DS, ES, SS","Code, data, extra, and stack segments. In a .COM layout code/data share a segment; ES is set to video memory for screen writes and temporarily set to CS for clearing data."],
 ["[score]","Read/write the memory byte named score. Brackets mean memory at an address; without brackets a label can mean its address."],
], [1.45*inch,4.85*inch], font=8)
H2("Instruction patterns you will see repeatedly")
table([
 ["Pattern","Plain-language interpretation"],
 ["MOV destination, source","Copy a value. The source stays unchanged."],
 ["CMP a, b then conditional jump","Compare as if subtracting, set CPU flags, then branch based on those flags. CMP does not keep the subtraction result."],
 ["JZ / JNZ, JB / JAE","Jump when zero / not zero; jump when below / above-or-equal in an unsigned comparison."],
 ["XOR reg, reg","Set a register to zero; also commonly used to clear a high byte before an array index."],
 ["INC / DEC, ADD / SUB","Change a counter or address by a small amount."],
 ["SHL / SHR","Shift left/right. Here SHL doubles indices; SHR divides an unsigned value by two."],
 ["PUSH / POP","Save and restore registers/values on the stack. Procedures use these to avoid unexpectedly changing their caller's registers."],
 ["CALL / RET","Call a procedure and return. CALL puts the return address on the stack."],
 ["LOOP label","Decrement CX and jump while CX is not zero."],
 ["REP STOSB / STOSW","Repeat store AL/AX at ES:DI, advancing DI; used for clearing arrays or the screen."],
 ["CLI / STI","Disable/enable maskable interrupts briefly while shared state or interrupt vectors are being changed."],
 ["IRET","Return from an interrupt, restoring flags and the interrupted code location/segment."],
 ["INT n","Ask BIOS/DOS service n to perform an operation, such as video mode setup or program exit."],
], [1.75*inch,4.55*inch], font=7.7)
P("<b>Flags in one sentence:</b> arithmetic and comparisons leave status bits in the CPU; conditional jumps inspect those bits. Learn the purpose of the branch in context instead of memorizing every flag.", "Callout")
page()

# architecture and startup
H1("3. Program structure and startup")
P("Although the file contains section labels such as constants.inc and video.asm, the supplied 11.asm.txt is organized as one NASM source listing with labeled sections. Those labels are comments, not separate files. The first instruction jumps over all data and helper routines to <font name='Courier'>start</font>.")
Code("""[bits 16]
[org 0x100]
cpu 8086
jmp start""")
P("This jump matters because the CPU must not begin executing bytes that represent strings, tables, or variables. Execution is deliberately redirected to the program entry point.")
H2("Startup sequence")
table([
 ["Step","Action","Why it matters"],
 ["1","cld","Makes string instructions such as LODSB/STOSB move forward through memory."],
 ["2","set_mode3","Calls BIOS video interrupt INT 10h to select 80x25 colour text mode; sets ES to B800h."],
 ["3","hide_cursor","Uses BIOS video service to hide the blinking text cursor."],
 ["4","hook_timer","Saves current INT 8 vector and installs timer_isr."],
 ["5","hook_keyboard","Saves current INT 9 vector and installs kb_isr."],
 ["6","main_menu","Runs menu, game, result, replay/menu/exit flow."],
 ["7","quit","Restores keyboard and timer vectors, resets video mode, returns to DOS with INT 21h AH=4Ch."],
], [0.45*inch,1.5*inch,4.35*inch])
H2("Main shared data")
table([
 ["Variable group","What it represents"],
 ["old8, old9","Original interrupt handler offset and segment, saved so the program can chain/restore."],
 ["ticks, lasttick","Timer tick count and the last tick the foreground loop processed."],
 ["kbuf, khead, ktail, kdown","16-entry circular key queue, its read/write positions, and held-key tracking."],
 ["gmode, gstate","Selected mode (single/co-op/exit) and current game outcome (play/win/lose/abort)."],
 ["score, mistakes, winat, speedat","Progress and mode-specific thresholds."],
 ["sw[4]","One byte for each switch; 0 or 1 chooses one of its outgoing routes."],
 ["t_act/t_pos/t_dest/...","Parallel arrays holding each train slot's active flag, cell, destination, interval, timer, and pending move."],
 ["occ[cell], claim[cell]","Current cell occupancy and temporary reservations for a movement update."],
], [1.8*inch,4.5*inch])
P("The arrays are “parallel” because the same train number selects corresponding entries across several arrays: slot 3's active status is t_act[3], position is t_pos[3], destination is t_dest[3], and so on. This is a simple fixed-size approach that avoids dynamic allocation.")
page()

# display
H1("4. How the display is drawn")
H2("Text mode memory")
P("The program uses 80 columns by 25 rows. Every screen position uses two bytes at B800: the character byte and its colour attribute byte. The offset of a position is <b>(row × 80 + column) × 2</b>. For example, row 4 column 10 is byte offset (4×80+10)×2 = 660.")
Code("""; putc receives AL=character, AH=attribute, DL=column, DH=row
mov al, 80
mul dh              ; AX = row * 80
add ax, bx          ; add column
shl ax, 1           ; two bytes per screen cell
mov di, ax
mov [es:di], ax      ; write character and colour together""")
P("A colour attribute is one byte: its high nibble is the background and its low nibble is the foreground. For example 1Fh means blue background and bright white foreground. The game gives A-D distinct colours so trains and stations are easy to recognize.")
H2("Drawing helpers")
table([
 ["Routine","Role"],
 ["putc","Writes one character and its attribute at a screen coordinate. It preserves the registers it temporarily uses."],
 ["puts","Reads a zero-terminated string with LODSB, calls putc for each character, and advances the column."],
 ["fill_rect","Fills a rectangular region with one character/attribute pair."],
 ["draw_frame","Draws the border around a rectangle using CP437 box glyphs."],
 ["print_dec2","Uses unsigned division by 10 to draw a two-digit number."],
 ["draw_track","Visits each cell record and draws its glyph."],
 ["draw_branches","Highlights the branch selected by each switch and dims the other branch."],
 ["draw_trains","Draws a train's destination letter on its current cell."],
 ["draw_hud / draw_panel","Refresh score/mistakes/time/speed and switch direction text."],
 ["draw_dynamic","Calls track, branch, train, HUD, and panel drawing in a controlled order."],
], [1.5*inch,4.8*inch])
P("The order is intentional: draw the rails first, overlay branch highlights, then overlay trains so a train letter remains visible. Finally refresh counters and switch labels.")
H2("How print_dec2 works")
P("For a value from 0 to 99, <font name='Courier'>div bl</font> with BL=10 divides AX by 10. The quotient in AL is the tens digit; the remainder in AH is the ones digit. Adding ASCII '0' converts each digit to a printable character. The routine assumes AH was zero before division and the value fits two digits.")
page()

# map
H1("5. Track map as a data structure")
P("The track is not hard-coded as a long series of movement branches. Instead, each rail location is a record of eight bytes. Movement and drawing routines use the same table, so the map is both the visual layout and the route graph.")
table([
 ["Offset","Meaning"],
 ["+0","Screen column"],
 ["+1","Screen row"],
 ["+2","Glyph to draw (horizontal/vertical/corner/junction or station letter)"],
 ["+3","Type: 0 normal rail, 1-4 switch number, or ASCII 'A'..'D' station"],
 ["+4","next0: ordinary next cell, or switch route selected when state is 0"],
 ["+5","next1: alternate route for switches; 0xFF for unused"],
 ["+6","Colour attribute"],
 ["+7","Padding/reserved byte"],
], [0.8*inch,5.5*inch])
H2("NASM macros generate the table")
P("<font name='Courier'>CELLDEF</font> emits one eight-byte record. <font name='Courier'>RUN</font> emits a line of many consecutive cells and makes each cell point to the following one, except its final cell, whose destination is supplied. <font name='Courier'>SWC</font> creates a switch record. <font name='Courier'>STN</font> creates a station. The assembler evaluates these macros at build time.")
Code("""%define IDX(label) ((label - celltab) / 8)
%macro RUN 8
  %rep count
    ; emit a cell; ordinary cells link to the next record
  %endrep
%endmacro""")
P("<font name='Courier'>IDX(label)</font> converts a label address to a cell number by subtracting the table base and dividing by the record size (8). This avoids manually counting dozens of cell indices. When runtime code gets a cell number, <font name='Courier'>get_cell</font> multiplies it by eight (three left shifts) and adds celltab.")
H2("Route logic")
table([
 ["Switch","State 0 route","State 1 route"],
 ["1","Entry 1 goes directly to A","Entry 1 joins the shared track"],
 ["2","Entry 2 goes directly to D","Entry 2 joins the shared track"],
 ["3","Turn off to station B","Continue along shared track to switch 4"],
 ["4","Turn to station C","Turn to station D"],
], [1.0*inch,2.6*inch,2.7*inch])
P("Switch state is checked only when a train is about to leave a switch cell. This creates an important gameplay detail: changing a switch before the train reaches it can change its route; once it has passed that switch, changing it will not reroute it.")
H2("Why two D stations?")
P("The map includes a station D on Entry 2's direct route and another D at the end of the shared-track branch. Both records have station type 'D'. The scoring logic compares a train's destination letter with the station record's type, so either D counts as the same destination.")
H2("Reachability masks")
P("Each entrance has a bit mask of legal destination letters. Bit 0 is A, bit 1 B, bit 2 C, bit 3 D. Entry 1 uses 0Fh (all four possible); Entry 2 uses 0Eh (B, C, D; not A). To select a random destination, the code chooses 0..3, creates 1 shifted left by that number, and repeats until that bit is present in the entrance's mask.")
page()

# interrupts
H1("6. Timer and keyboard interrupts")
H2("Interrupt vector table (IVT)")
P("At physical address zero, the Interrupt Vector Table stores a four-byte pointer for each interrupt: a 16-bit offset followed by a 16-bit segment. INT 8 is the timer IRQ handler and INT 9 is the keyboard IRQ handler in this DOS-era design. The program saves each old pointer, disables interrupts while changing it, and installs its own handler.")
H2("Timer: count then chain")
Code("""timer_isr:
    inc word [cs:ticks]
    jmp far [cs:old8]""")
P("The handler increments a word-sized tick count, then far-jumps to the original BIOS timer handler. Chaining lets BIOS keep its own timekeeping and interrupt acknowledgement behavior. The <font name='Courier'>cs:</font> override accesses the program's data through its code segment, which is useful in interrupt code.")
P("A PC timer tick is about 18.2 times per second. INIT_INTERVAL=6 therefore means roughly 6/18.2 = 0.33 seconds between eligible movements. The source's displayed game time is derived from ticks using the approximation 5 seconds per 91 ticks.")
H2("Keyboard: interrupt producer, main-loop consumer")
P("INT 9 reads the keyboard controller scan code from I/O port 60h. The high bit indicates a key release. The handler records key-down state to ignore typematic repeats, places new make codes in a 16-byte ring buffer, acknowledges the PIC with an EOI write to port 20h, and returns with IRET.")
Code("""; ring queue wraps at 16
inc bx
and bx, 15
mov [ktail], bx""")
P("The interrupt handler should be short: it records the key and exits. kb_get later removes one queued key in normal program flow. kb_game translates scan codes into game actions. This separation avoids doing drawing and game logic inside the hardware interrupt.")
H2("Keyboard mapping")
table([
 ["Context","Keys and effect"],
 ["Menu","Up/down changes selection; Enter chooses; 1 selects single; 2 selects co-op; Escape exits."],
 ["Single-player","1, 2, 3, 4 toggle switches 1, 2, 3, 4."],
 ["Co-op","Player 1: 1 and 2 toggle switches 1 and 2. Player 2: J and K toggle switches 3 and 4."],
 ["During play","Escape sets state GS_ABORT and returns to menu."],
 ["Win/loss screen","R replays same mode, M returns to menu, Escape exits."],
], [1.3*inch,5.0*inch])
P("<b>Technical note for an advanced viva follow-up:</b> in kb_isr the producer computes the next tail and checks whether it equals the head to detect a full ring. The source writes the scan code into the current tail slot before performing that full check, so if the ring is already full it can overwrite one queued byte even though the tail is not advanced. In ordinary play this is unlikely, but it is a limitation of the supplied queue implementation.")
page()

# train spawning & movement
H1("7. Train spawning and movement")
H2("Train slots")
P("MAXT is eight. Every train uses one slot index from 0 to 7. t_act says whether the slot is occupied by an active train. t_pos gives its cell index, t_dest gives its target letter, t_int is its personal movement interval, and t_cnt counts ticks toward that interval. Eight slots exceed the brief's minimum of five.")
H2("spawn_train, step by step")
table([
 ["Step","What happens"],
 ["1","Increment spawn_cnt and compare it with spawn_delay. If not due, return."],
 ["2","Use the pseudo-random generator to choose entrance 1 or 2."],
 ["3","Check occ at that entrance. If busy, try the other entrance; if both are busy, wait until a later tick."],
 ["4","Find an inactive train slot. If no slot is free, do not spawn."],
 ["5","Activate the slot, set its position, initialize its movement counter, and mark its entrance occupied using slot+1 (zero means empty)."],
 ["6","Pick a destination allowed by the selected entrance's reachability mask."],
 ["7","Copy the current global interval into this train's t_int."],
 ["8","Reset the spawn counter and choose the next delay: 36 + a random value 0..31 ticks."],
], [0.55*inch,5.75*inch])
P("A train stores its own interval when spawned. That detail makes it possible for the speed-up routine to adjust trains already on screen as well as the global interval for future trains.")
H2("Pseudo-random number generator")
P("seed_rand reads BIOS ticks since midnight using INT 1Ah, combines the words into a seed, and forces the seed odd. rand updates a 16-bit linear congruential value: seed = seed × 25173 + 13849 (low 16 bits kept), returning the high byte. This is pseudo-random: it is deterministic for a given seed and good enough for variation in a small game, but it is not cryptographically secure.")
H2("Two-phase collision-safe movement")
P("The core design is move_trains. It first clears the 256-byte claim table. Phase 1 decides which trains may move, without changing the occupancy table. Phase 2 commits the granted moves.")
table([
 ["Phase 1: decide/reserve","Phase 2: commit"],
 ["For each train, increase t_cnt. If it has not reached t_int, leave it in place.","For every approved mover, clear occ for its old cell."],
 ["When due, reset t_cnt and call next_cell to compute the intended cell.","Copy t_new into t_pos."],
 ["Permit movement only if occ[target] is zero and claim[target] is zero.","If target is a station, deactivate the train and score/mistake it."],
 ["Set claim[target]=1, t_new=target, t_mov=1.","Otherwise write slot+1 into occ[target]."],
], [3.1*inch,3.2*inch])
P("<b>Why check both arrays?</b> occ represents cells occupied at the start of the movement update. Since it is not modified during decision phase, a train cannot move into a cell that another train is about to leave; this conservative rule prevents overlap and head-on swaps. claim prevents two trains from selecting the same empty target during this same update.")
P("The start index rotates using rot and MAXT-1. Since MAXT=8 is a power of two, AND 7 wraps a slot index cheaply. Incrementing rot each update makes priority fair over time when multiple trains request one cell.")
H2("A conflict example")
P("Imagine train 0 and train 5 both request the same currently empty cell. The first eligible train sees occ=0 and claim=0, marks the claim, and gets permission. The second sees claim=1 and waits. Which one wins changes as the rotating start changes. Nobody is penalized for waiting.")
H2("Station arrival")
P("After a granted move is committed, the destination cell's type byte is inspected. Types below ASCII 'A' are rail or switch cells and become occupied normally. A type 'A'..'D' is a station: the train is removed. If station letter equals t_dest, score increments; otherwise mistakes increments and beep is called.")
page()

# scores timers
H1("8. Score, time, speed, and game state")
H2("Score and mistake rules")
P("Only station arrival changes score or mistakes. A train waiting because its next cell is occupied does not create a penalty. A train is removed at any station, whether correct or wrong. check_state runs after each game update.")
table([
 ["Condition","Result"],
 ["Score reaches winat","GS_WIN"],
 ["Mistakes reaches MAXMIST (5)","GS_LOSE"],
 ["Player presses Escape during game","GS_ABORT"],
 ["Otherwise","GS_PLAY continues"],
], [3.0*inch,3.3*inch])
P("The check order checks losing at five mistakes before checking the win threshold. Because one update can potentially change counters, this defines which state wins if both thresholds ever become true in the same update.")
H2("One-time speed increase")
table([
 ["Mode","Initial movement interval","Speed-up threshold","Interval after speed-up","Win target"],
 ["Single-player","6 ticks","6 correct","3 ticks","10"],
 ["Co-op","6 ticks","12 correct","3 ticks","20"],
], [1.25*inch,1.2*inch,1.35*inch,1.25*inch,1.15*inch])
P("When the score first reaches speedat, check_state calls apply_speedup. The routine halves t_int for all eight slots and halves the global interval for future spawns. It uses SHR (integer divide by two) and clamps a zero result to one tick. The speeded flag prevents a second halving. The banner stays visible for 54 ticks, about three seconds.")
P("Although the routine visits inactive slots too, only active slots matter immediately. A later spawn copies the halved global interval into its own slot.")
H2("Elapsed time")
P("get_time converts timer ticks to seconds using seconds = ticks × 5 / 91, reflecting approximately 18.2 ticks/second. It then divides seconds by 60 to get minutes in AX and remainder seconds in DX. Minutes are capped at 99 because the display prints two digits. Timer count is reset in reset_game, so replay starts over.")
H2("Reset and replay")
P("reset_game clears the contiguous block from rt_start to rt_end with REP STOSB, which resets switches, every train array, occupancy, and claims. It then resets score, mistakes, speed, state, mode-dependent targets, tick counters, keyboard queue, and random seed. end_screen returns 0 for replay, 1 for menu, or 2 for exit; main checks that value and selects the next flow.")
P("<b>Interrupt cleanup is part of correctness:</b> before DOS exit the program restores the original INT 9 and INT 8 vectors. Leaving its own handler installed after the code exits would send future hardware interrupts to memory that no longer belongs to the running program.")
page()

# line map and demo
H1("9. Source code map and demo plan")
P("Line numbers below refer to the supplied 11.asm.txt as received. They help you jump to the main ideas while explaining; they are not a substitute for understanding the flow.")
table([
 ["Approx. source lines","Section / symbols","What to point out"],
 ["1-75","Entry, constants, scan codes","16-bit .COM setup; rules and key definitions"],
 ["77-194","Variables and display strings","State storage and UI text"],
 ["196-286","Map macros and celltab","8-byte cell graph, switches, stations, route masks"],
 ["288-456","Video routines","B800 text memory, coordinate conversion, strings, frames, decimal output"],
 ["458-488","seed_rand / rand","BIOS-seeded LCG pseudo-random generator"],
 ["490-613","Timer and keyboard ISRs / queue","Save/install/restore vectors, count ticks, queue keys"],
 ["615-669","kb_game","Map key scan codes to switch state toggles and Escape"],
 ["672-920","Cell lookup and drawing","Decode graph and render map/panel/static labels"],
 ["922-1118","spawn_train / move_trains / apply_speedup","Spawn, collision handling, scoring, interval updates"],
 ["1120-1295","draw_trains / beep / score / HUD","Feedback and visible counters"],
 ["1298-1523","Menu and end screen","Mode selection and replay/menu/exit choice"],
 ["1525-1639","reset_game / update / main loop","Fresh game, one-tick update and complete program flow"],
], [1.25*inch,2.05*inch,3.0*inch], font=7.5)
H2("A clean 3-minute demonstration")
table([
 ["Time","Show / say"],
 ["0:00-0:30","Introduce the game, objective, two modes, and the destination-letter rule."],
 ["0:30-1:00","Point at switches 1-4 and explain state 0/1 for each. Mention co-op controls."],
 ["1:00-1:40","Start a game. Show a train letter; explain that it identifies the station it must reach. Toggle a switch before the train arrives."],
 ["1:40-2:20","Open move_trains in the source. Explain phase 1 checks occ and claim, phase 2 updates position and score/mistakes."],
 ["2:20-2:45","Point to MAXT, speed threshold, win target, and mistake limit."],
 ["2:45-3:00","Explain reset_game clears state and quit restores both interrupt vectors before returning to DOS."],
], [0.7*inch,5.6*inch])
P("During live play, make deliberate switch decisions based on train letters. For a train that needs B, switch 3 must be state 0 when the train reaches switch 3. For a C train sent onto the shared line, use switch 3 state 1 and switch 4 state 0 when it reaches those switches. The project brief's example emphasizes timing: changing a switch too early or late can send the wrong train to the wrong station.")
page()

# Q&A 1
H1("10. Viva practice: core questions")
qa1=[
("What does [org 0x100] mean?","It tells NASM to calculate addresses as if the .COM image begins at offset 0100h, which is where DOS starts executing the loaded program."),
("Why jump to start at the top?","The bytes after the initial jump include data, strings, constants, and procedures. The CPU must skip those and begin at the real entry point."),
("What is an interrupt?","A controlled transfer of execution to a handler, often triggered by hardware. The timer and keyboard can interrupt the main program so events are not missed while it is waiting."),
("Why does the timer handler chain to the old handler?","So the BIOS still updates its clock and performs its normal timer work. The game adds its own tick count, then lets the original handler run."),
("Why use a key queue?","Keyboard input can arrive asynchronously. The interrupt quickly records a key; the main program reads and processes it later, outside the interrupt handler."),
("What is a scan code?","A hardware keyboard identifier for a physical key. It is different from the printable ASCII character. For example the program compares the scan code constants for 1, J, and Escape."),
("What is a .COM program?","A simple DOS executable loaded into one segment, beginning at offset 0100h, with code and data laid out together."),
("Why is DS/CS/ES important?","Real-mode addresses use a segment and an offset. This code uses the program segment for its variables and B800h as ES when writing to colour text memory."),
("Why store a character and attribute as a word?","A text screen cell consists of two adjacent bytes. Writing the character/colour pair together is a convenient single word store."),
("Why have a track table?","It gives one shared representation for both rendering and routing. A cell knows its coordinates, glyph, type, and successor cells."),
("What does IDX(label) calculate?","The cell number: the byte distance between the label and celltab divided by eight, because each cell record is eight bytes."),
("Why are NASM macros useful here?","They generate repetitive cell records and calculate sequential links at assembly time, reducing manual cell-index arithmetic."),
("What does occ store?","For each track cell, zero means empty; otherwise it stores train slot number plus one. Plus one reserves zero as the empty marker."),
("What does claim store?","A temporary reservation for a target cell during one movement update. It prevents a second train from choosing the same empty cell."),
("Why is movement split into two phases?","First decide all moves against a stable snapshot and reserve targets; then change positions/occupancy. This avoids order-dependent collisions."),
]
for q,a in qa1:
    story.append(KeepTogether([Paragraph("<b>Q. "+q+"</b>",styles["Qx"]),Paragraph("<b>A.</b> "+a,styles["Bodyx"])]))
page()

# Q&A 2
H1("11. Viva practice: logic and design questions")
qa2=[
("What happens if two trains want the same empty cell?","The first in the rotating priority order claims it; the other sees claim[target] already set and waits."),
("Why rotate priority?","Without rotation, a lower-index train might consistently win every conflict. Rotating gives different slots the first chance over time."),
("Why use MAXT=8?","It supports eight simultaneous trains, exceeding the brief's minimum of five. Being a power of two also makes wrapping a slot index easy with AND 7."),
("Why can Entry 2 not get destination A?","Its reachability mask is 0Eh, which has bits for B, C, and D but not A. The random destination loop retries until it chooses an allowed bit."),
("How is a correct delivery detected?","When a move reaches a station, the station type letter is compared with the train's t_dest letter. Equal increments score; unequal increments mistakes."),
("Does waiting cause a mistake?","No. A mistake occurs only when a train actually reaches a station whose letter does not match its destination."),
("How does a switch affect a train?","When next_cell is called for a switch cell, it reads that switch's current state and selects next0 or next1 from the cell record."),
("How does speed-up affect existing trains?","apply_speedup halves every train slot's movement interval, with a minimum of one tick."),
("How does it affect future trains?","It halves the global interval too, and spawn_train copies that value into a newly spawned train's t_int."),
("Why use integer division for speed-up?","The specification calls for halving in whole timer ticks. SHR performs unsigned division by two; a clamp prevents zero, which would mean an invalid interval."),
("How is elapsed time calculated?","Ticks are converted using 5/91 seconds per tick, then divided by 60 into minutes and seconds."),
("What does reset_game reset?","The route switches, train arrays, occupancy/claim tables, counters, speed state, timer counters, input queue, game state, and random seed."),
("What does Escape do while playing?","kb_game sets gstate to GS_ABORT. run_game stops and the outer main flow returns to the menu."),
("What are the three end-screen choices?","R returns 0 and replays the same mode; M returns 1 and opens the menu; Escape returns 2 and exits."),
("Why restore interrupt vectors before exit?","Because handlers point into this program. DOS must get its original timer and keyboard handlers back before the program terminates."),
]
for q,a in qa2:
    story.append(KeepTogether([Paragraph("<b>Q. "+q+"</b>",styles["Qx"]),Paragraph("<b>A.</b> "+a,styles["Bodyx"])]))
H2("If the examiner asks about limitations")
P("Answer accurately and calmly: “This is a fixed-size demonstration game. It supports eight train slots and a fixed track. Randomness is a simple pseudo-random generator. The keyboard queue is small, so extremely rapid input could overflow it. The game uses direct B800 video memory and real-mode interrupt vectors, so it is designed for a DOS-compatible 8086 environment such as DOSBox, not a modern protected-mode operating system.”")
page()

# Cheatsheet & checklist
H1("12. One-page memory sheet and final preparation")
H2("Values worth remembering")
table([
 ["Name","Value / purpose"],
 ["MAXT","8 train slots"],
 ["MAXMIST","5 mistakes to lose"],
 ["WIN_SINGLE / WIN_COOP","10 / 20 correct deliveries"],
 ["SPEED_SINGLE / SPEED_COOP","Speed-up at 6 / 12 correct deliveries"],
 ["INIT_INTERVAL","6 timer ticks, halved to 3 by speed-up"],
 ["SPAWN_BASE","36 ticks plus random 0..31"],
 ["BANNER_TICKS","54 ticks, roughly 3 seconds"],
 ["VIDSEG","B800h colour text screen"],
 ["INT 8 / INT 9","Timer / keyboard handlers used by this program"],
 ["DOS exit","INT 21h with AH=4Ch"],
], [2.0*inch,4.3*inch])
H2("A useful vocabulary")
B("<b>ISR:</b> Interrupt Service Routine, the handler that runs for an interrupt.")
B("<b>IVT:</b> Interrupt Vector Table, the real-mode table of interrupt handler addresses.")
B("<b>Make code:</b> scan code sent when a key is pressed; break/release code has bit 7 set here.")
B("<b>Ring buffer:</b> fixed-size queue that wraps its indices back to the beginning.")
B("<b>Occupancy:</b> which train is currently on which track cell.")
B("<b>Reservation/claim:</b> temporary permission for one train to enter a target cell during the current update.")
B("<b>State machine:</b> program behavior selected by a state value such as PLAY, WIN, LOSE, or ABORT.")
H2("Before the demonstration")
B("Practice the 60-second explanation until it sounds natural, not memorized.")

B("Be ready to open move_trains, next_cell, spawn_train, kb_game, reset_game, and quit.")
B("Explain the collision rule using occ and claim; this is the strongest algorithmic part of the project.")
B("If the environment is DOSBox, demonstrate changing a switch before a train reaches it and watch its destination outcome.")
B("Avoid claiming that the random generator is truly random or that the game runs natively under modern Windows.")


def footer(canvas, doc):
    canvas.saveState()
    w,h=letter
    if doc.page>1:
        canvas.setStrokeColor(HexColor("#D9E2E8"))
        canvas.setLineWidth(.5)
        canvas.line(.65*inch,.55*inch,w-.65*inch,.55*inch)
        canvas.setFont("Helvetica",7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(.68*inch,.37*inch,"SWITCHYARD | 8086 ASSEMBLY VIVA GUIDE")
        canvas.drawRightString(w-.68*inch,.37*inch,str(doc.page))
    canvas.restoreState()

doc=SimpleDocTemplate(str(OUT), pagesize=letter, rightMargin=.65*inch, leftMargin=.65*inch,
    topMargin=.62*inch, bottomMargin=.72*inch, title="SwitchYard 8086 Assembly Project Viva Guide",
    author="OpenAI")
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT.resolve())




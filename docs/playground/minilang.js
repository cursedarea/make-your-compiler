/* MiniLang - browser port of the MiniLang compiler pipeline (lexer -> parser -> codegen -> VM).
 * Mirrors src/lexer.py, src/parser.py, src/codegen.py, src/vm.py from this repository.
 * Exposes: MiniLang.run(source) -> { output, lines, instructions }
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MiniLang = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  class MiniLangError extends Error {}
  class LexerError extends MiniLangError {}
  class ParseError extends MiniLangError {}
  class CodeGenError extends MiniLangError {}
  class VMError extends MiniLangError {}

  const KEYWORDS = { let: true, print: true, if: true, else: true, while: true };
  const TWO_CHAR_OPS = { '==': 'EQ', '!=': 'NEQ', '>=': 'GTE', '<=': 'LTE' };
  const ONE_CHAR_OPS = { '+': 'PLUS', '-': 'MINUS', '*': 'STAR', '/': 'SLASH', '=': 'ASSIGN', '>': 'GT', '<': 'LT', '(': 'LPAREN', ')': 'RPAREN', '{': 'LBRACE', '}': 'RBRACE', ';': 'SEMI' };

  // ---------- Stage 1: Lexer ----------
  class Lexer {
    constructor(source) { this.source = source; this.pos = 0; this.line = 1; this.tokens = []; }
    peek(offset) { const i = this.pos + (offset || 0); return i < this.source.length ? this.source[i] : ''; }
    advance() { const ch = this.source[this.pos++]; if (ch === '\n') this.line++; return ch; }
    tokenize() {
      while (this.pos < this.source.length) {
        const ch = this.peek();
        if (ch === ' ' || ch === '\t' || ch === '\r' || ch === '\n') { this.advance(); continue; }
        if (ch === '#') { while (this.pos < this.source.length && this.peek() !== '\n') this.advance(); continue; }
        if (ch >= '0' && ch <= '9') { this.readNumber(); continue; }
        if ((ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z') || ch === '_') { this.readIdent(); continue; }
        const two = this.source.slice(this.pos, this.pos + 2);
        if (TWO_CHAR_OPS[two]) { const line = this.line; this.advance(); this.advance(); this.tokens.push({ type: TWO_CHAR_OPS[two], value: two, line }); continue; }
        if (ch === '!') throw new LexerError("Unexpected character '!' on line " + this.line);
        if (ONE_CHAR_OPS[ch]) { const line = this.line; this.advance(); this.tokens.push({ type: ONE_CHAR_OPS[ch], value: ch, line }); continue; }
        throw new LexerError("Unrecognized character '" + ch + "' on line " + this.line);
      }
      this.tokens.push({ type: 'EOF', value: null, line: this.line });
      return this.tokens;
    }
    readNumber() {
      const line = this.line; let text = '';
      while (this.pos < this.source.length && this.peek() >= '0' && this.peek() <= '9') text += this.advance();
      this.tokens.push({ type: 'NUMBER', value: parseInt(text, 10), line });
    }
    readIdent() {
      const line = this.line; let text = '';
      while (this.pos < this.source.length) {
        const c = this.peek();
        if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c === '_') text += this.advance(); else break;
      }
      if (KEYWORDS[text]) this.tokens.push({ type: text.toUpperCase(), value: text, line });
      else this.tokens.push({ type: 'IDENT', value: text, line });
    }
  }

  // ---------- Stage 2: Parser ----------
  const COMPARISON_OPS = { EQ: '==', NEQ: '!=', GT: '>', LT: '<', GTE: '>=', LTE: '<=' };
  const TERM_OPS = { PLUS: '+', MINUS: '-' };
  const FACTOR_OPS = { STAR: '*', SLASH: '/' };

  class Parser {
    constructor(tokens) { this.tokens = tokens; this.pos = 0; }
    current() { return this.tokens[this.pos]; }
    advance() { return this.tokens[this.pos++]; }
    expect(type) {
      if (this.current().type !== type) throw new ParseError('Expected ' + type + ', got ' + this.current().type + ' on line ' + this.current().line);
      return this.advance();
    }
    parse() {
      const statements = [];
      while (this.current().type !== 'EOF') statements.push(this.statement());
      return { type: 'Program', statements };
    }
    statement() {
      const t = this.current().type;
      if (t === 'LET') return this.letStmt();
      if (t === 'PRINT') return this.printStmt();
      if (t === 'IF') return this.ifStmt();
      if (t === 'WHILE') return this.whileStmt();
      if (t === 'IDENT') return this.assignStmt();
      throw new ParseError('Unexpected token ' + t + ' on line ' + this.current().line);
    }
    letStmt() {
      const line = this.current().line;
      this.expect('LET');
      const name = this.expect('IDENT').value;
      this.expect('ASSIGN');
      const expr = this.expr();
      this.expect('SEMI');
      return { type: 'Let', name, expr, line };
    }
    assignStmt() {
      const line = this.current().line;
      const name = this.expect('IDENT').value;
      this.expect('ASSIGN');
      const expr = this.expr();
      this.expect('SEMI');
      return { type: 'Assign', name, expr, line };
    }
    printStmt() {
      const line = this.current().line;
      this.expect('PRINT');
      const expr = this.expr();
      this.expect('SEMI');
      return { type: 'Print', expr, line };
    }
    ifStmt() {
      const line = this.current().line;
      this.expect('IF'); this.expect('LPAREN');
      const condition = this.expr();
      this.expect('RPAREN');
      const thenBlock = this.block();
      let elseBlock = null;
      if (this.current().type === 'ELSE') { this.advance(); elseBlock = this.block(); }
      return { type: 'If', condition, thenBlock, elseBlock, line };
    }
    whileStmt() {
      const line = this.current().line;
      this.expect('WHILE'); this.expect('LPAREN');
      const condition = this.expr();
      this.expect('RPAREN');
      const body = this.block();
      return { type: 'While', condition, body, line };
    }
    block() {
      this.expect('LBRACE');
      const statements = [];
      while (this.current().type !== 'RBRACE') statements.push(this.statement());
      this.expect('RBRACE');
      return statements;
    }
    expr() { return this.comparison(); }
    comparison() {
      let left = this.term();
      while (COMPARISON_OPS[this.current().type]) {
        const op = this.advance();
        left = { type: 'BinOp', op: COMPARISON_OPS[op.type], left, right: this.term(), line: op.line };
      }
      return left;
    }
    term() {
      let left = this.factor();
      while (TERM_OPS[this.current().type]) {
        const op = this.advance();
        left = { type: 'BinOp', op: TERM_OPS[op.type], left, right: this.factor(), line: op.line };
      }
      return left;
    }
    factor() {
      let left = this.primary();
      while (FACTOR_OPS[this.current().type]) {
        const op = this.advance();
        left = { type: 'BinOp', op: FACTOR_OPS[op.type], left, right: this.primary(), line: op.line };
      }
      return left;
    }
    primary() {
      const tok = this.current();
      if (tok.type === 'NUMBER') { this.advance(); return { type: 'Number', value: tok.value, line: tok.line }; }
      if (tok.type === 'IDENT') { this.advance(); return { type: 'Var', name: tok.value, line: tok.line }; }
      if (tok.type === 'LPAREN') { this.advance(); const e = this.expr(); this.expect('RPAREN'); return e; }
      throw new ParseError('Unexpected token ' + tok.type + ' on line ' + tok.line);
    }
  }

  // ---------- Stage 3: Code generator ----------
  const BIN_OPS = { '+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV', '==': 'EQ', '!=': 'NEQ', '>': 'GT', '<': 'LT', '>=': 'GTE', '<=': 'LTE' };

  class CodeGenerator {
    constructor() { this.instructions = []; }
    emit(op, operand) { this.instructions.push([op, operand === undefined ? null : operand]); return this.instructions.length - 1; }
    generate(program) {
      for (const stmt of program.statements) this.compileStmt(stmt);
      this.emit('HALT');
      return this.instructions;
    }
    compileStmt(node) {
      if (node.type === 'Let' || node.type === 'Assign') { this.compileExpr(node.expr); this.emit('STORE', node.name); }
      else if (node.type === 'Print') { this.compileExpr(node.expr); this.emit('PRINT'); }
      else if (node.type === 'If') this.compileIf(node);
      else if (node.type === 'While') this.compileWhile(node);
      else throw new CodeGenError('Unknown statement node: ' + node.type);
    }
    compileIf(node) {
      this.compileExpr(node.condition);
      const jmpIfFalse = this.emit('JMP_IF_FALSE', null);
      for (const s of node.thenBlock) this.compileStmt(s);
      if (node.elseBlock !== null) {
        const jmpEnd = this.emit('JMP', null);
        const elseStart = this.instructions.length;
        this.instructions[jmpIfFalse] = ['JMP_IF_FALSE', elseStart];
        for (const s of node.elseBlock) this.compileStmt(s);
        this.instructions[jmpEnd] = ['JMP', this.instructions.length];
      } else {
        this.instructions[jmpIfFalse] = ['JMP_IF_FALSE', this.instructions.length];
      }
    }
    compileWhile(node) {
      const condStart = this.instructions.length;
      this.compileExpr(node.condition);
      const jmpIfFalse = this.emit('JMP_IF_FALSE', null);
      for (const s of node.body) this.compileStmt(s);
      this.emit('JMP', condStart);
      this.instructions[jmpIfFalse] = ['JMP_IF_FALSE', this.instructions.length];
    }
    compileExpr(node) {
      if (node.type === 'Number') this.emit('PUSH', node.value);
      else if (node.type === 'Var') this.emit('LOAD', node.name);
      else if (node.type === 'BinOp') {
        this.compileExpr(node.left);
        this.compileExpr(node.right);
        const op = BIN_OPS[node.op];
        if (!op) throw new CodeGenError('Unknown operator: ' + node.op);
        this.emit(op);
      } else throw new CodeGenError('Unknown expression node: ' + node.type);
    }
  }

  // ---------- Stage 4: Virtual machine ----------
  class VM {
    constructor(options) {
      this.stack = [];
      this.variables = {};
      this.out = [];
      this.steps = 0;
      this.maxSteps = (options && options.maxSteps) || 1000000;
    }
    pop() {
      if (!this.stack.length) throw new VMError('Stack underflow - corrupted bytecode or compiler bug');
      return this.stack.pop();
    }
    run(instructions) {
      let pc = 0;
      while (pc < instructions.length) {
        if (++this.steps > this.maxSteps) throw new VMError('Execution limit exceeded (possible infinite loop)');
        const op = instructions[pc][0];
        const operand = instructions[pc][1];
        if (op === 'PUSH') this.stack.push(operand);
        else if (op === 'LOAD') {
          if (!(operand in this.variables)) throw new VMError('Undefined variable: ' + operand);
          this.stack.push(this.variables[operand]);
        }
        else if (op === 'STORE') this.variables[operand] = this.pop();
        else if (op === 'ADD' || op === 'SUB' || op === 'MUL' || op === 'DIV' || op === 'GT' || op === 'LT' || op === 'EQ' || op === 'NEQ' || op === 'GTE' || op === 'LTE') {
          const b = this.pop(), a = this.pop();
          let v;
          if (op === 'ADD') v = a + b;
          else if (op === 'SUB') v = a - b;
          else if (op === 'MUL') v = a * b;
          else if (op === 'DIV') { if (b === 0) throw new VMError('Division by zero'); v = Math.floor(a / b); }
          else if (op === 'GT') v = a > b ? 1 : 0;
          else if (op === 'LT') v = a < b ? 1 : 0;
          else if (op === 'EQ') v = a === b ? 1 : 0;
          else if (op === 'NEQ') v = a !== b ? 1 : 0;
          else if (op === 'GTE') v = a >= b ? 1 : 0;
          else v = a <= b ? 1 : 0;
          this.stack.push(v);
        }
        else if (op === 'PRINT') this.out.push(String(this.pop()));
        else if (op === 'JMP') { pc = operand; continue; }
        else if (op === 'JMP_IF_FALSE') { if (!this.pop()) { pc = operand; continue; } }
        else if (op === 'HALT') return this.out;
        else throw new VMError('Unknown opcode: ' + op);
        pc++;
      }
      return this.out;
    }
  }

  function compile(source) {
    return new CodeGenerator().generate(new Parser(new Lexer(source).tokenize()).parse());
  }
  function run(source, options) {
    const instructions = compile(source);
    const lines = new VM(options).run(instructions);
    return { output: lines.join('\n'), lines, instructions };
  }
  return { run, compile, tokenize: function (s) { return new Lexer(s).tokenize(); }, Lexer, Parser, CodeGenerator, VM, MiniLangError, LexerError, ParseError, CodeGenError, VMError };
});

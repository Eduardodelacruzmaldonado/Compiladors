import sys

def parse_grammar(input_text):
    grammar = {}
    lines = [line.strip() for line in input_text.split('\n') if line.strip()]
    for line in lines:
        if '->' not in line:
            print(f"Error: Línea mal formateada: {line}")
            return None
        lhs, rhs = line.split('->')
        lhs = lhs.strip()
        productions = [p.strip() for p in rhs.split('|')]
        if lhs not in grammar:
            grammar[lhs] = []
        for prod in productions:
            grammar[lhs].append(prod.split())
    return grammar

def check_left_recursion(grammar):
    for nt, prods in grammar.items():
        for prod in prods:
            if prod and prod[0] == nt:
                return nt
    return None

def check_undefined_symbols(grammar):
    defined_nts = set(grammar.keys())
    for nt, prods in grammar.items():
        for prod in prods:
            for symbol in prod:
                # Si el símbolo empieza con mayúscula, lo consideramos No Terminal (convención común)
                # o si está en la gramática. Si no está definido en el LHS, es un error.
                if symbol[0].isupper() and symbol not in defined_nts and symbol not in ['EPS', 'null']:
                    return symbol
    return None

def get_first_sets(grammar):
    first = {nt: set() for nt in grammar}
    non_terminals = list(grammar.keys())
    
    changed = True
    while changed:
        changed = False
        for nt in non_terminals:
            before_size = len(first[nt])
            for prod in grammar[nt]:
                if not prod or prod[0] in ['EPS', 'null']:
                    first[nt].add('EPS')
                else:
                    for i, symbol in enumerate(prod):
                        if not symbol[0].isupper(): # Terminal
                            first[nt].add(symbol)
                            break
                        else: # No Terminal
                            symbol_first = first.get(symbol, set())
                            first[nt].update(symbol_first - {'EPS'})
                            if 'EPS' not in symbol_first:
                                break
                            if i == len(prod) - 1:
                                first[nt].add('EPS')
            if len(first[nt]) != before_size:
                changed = True
    return first

def get_follow_sets(grammar, first_sets, start_symbol):
    follow = {nt: set() for nt in grammar}
    follow[start_symbol].add('$')
    
    changed = True
    while changed:
        changed = False
        for nt in grammar:
            before_size = len(follow[nt])
            for lhs, prods in grammar.items():
                for prod in prods:
                    for i, symbol in enumerate(prod):
                        if symbol in grammar: # Is No Terminal
                            rest = prod[i+1:]
                            if not rest:
                                follow[symbol].update(follow[lhs])
                            else:
                                # Calculate First of the rest
                                rest_first = set()
                                for j, next_symbol in enumerate(rest):
                                    if not next_symbol[0].isupper():
                                        rest_first.add(next_symbol)
                                        break
                                    else:
                                        nf = first_sets.get(next_symbol, set())
                                        rest_first.update(nf - {'EPS'})
                                        if 'EPS' not in nf:
                                            break
                                        if j == len(rest) - 1:
                                            rest_first.add('EPS')
                                
                                follow[symbol].update(rest_first - {'EPS'})
                                if 'EPS' in rest_first:
                                    follow[symbol].update(follow[lhs])
            if len(follow[nt]) != before_size:
                changed = True
    return follow

def main():
    print("--- Calculador de Conjuntos Primero y Siguiente ---")
    while True:
        print("\nIngrese la gramática (Formato: Variable -> Produccion1 | Produccion2).")
        print("Escriba 'FIN' en una línea sola para terminar la entrada.")
        print("Use 'EPS' o 'null' para el símbolo vacío.")
        
        input_lines = []
        while True:
            line = input()
            if line.upper() == 'FIN':
                break
            input_lines.append(line)
        
        if not input_lines:
            break
            
        grammar_text = '\n'.join(input_lines)
        grammar = parse_grammar(grammar_text)
        
        if not grammar:
            continue
            
        # Validaciones
        lr = check_left_recursion(grammar)
        if lr:
            print(f"\n¡ERROR! Se detectó recursión por la izquierda en: {lr}")
            print("El programa no puede continuar con esta gramática.")
            continue
            
        undefined = check_undefined_symbols(grammar)
        if undefined:
            print(f"\n¡ERROR! El símbolo '{undefined}' no tiene una producción definida.")
            continue
            
        start_symbol = list(grammar.keys())[0]
        first_sets = get_first_sets(grammar)
        follow_sets = get_follow_sets(grammar, first_sets, start_symbol)
        
        print("\nRESULTADOS:")
        print(f"{'No Terminal':<15} | {'Primero':<25} | {'Siguiente':<25}")
        print("-" * 70)
        for nt in grammar:
            f_str = "{" + ", ".join(sorted(first_sets[nt])) + "}"
            s_str = "{" + ", ".join(sorted(follow_sets[nt])) + "}"
            print(f"{nt:<15} | {f_str:<25} | {s_str:<25}")
            
        cont = input("\n¿Desea ingresar otra gramática? (s/n): ")
        if cont.lower() != 's':
            break

if __name__ == "__main__":
    main()

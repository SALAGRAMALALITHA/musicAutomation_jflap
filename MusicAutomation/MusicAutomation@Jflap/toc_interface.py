import xml.etree.ElementTree as ET
import csv
import os

class FiniteAutomaton:
    """
    A class to represent a deterministic finite automaton (DFA).
    """
    def __init__(self, states, alphabet, transitions, initial_state, final_states, state_names):
        self.states = states
        self.alphabet = alphabet
        self.transitions = transitions
        self.initial_state = initial_state
        self.final_states = final_states
        self.state_names = state_names  # Store the mapping from state ID to name

    def is_accepted(self, input_string):
        """
        Processes an input string, showing step-by-step transitions with state names.
        Returns a tuple containing a boolean (if accepted) and a list of strings
        representing the trace of the execution.
        """
        trace = []
        current_state = self.initial_state
        path = [current_state]

        # Helper function to get the formatted name of a state
        def get_state_name(state_id):
            return self.state_names.get(state_id, f"ID:{state_id}")

        if not input_string:
            accepted = current_state in self.final_states
            trace.append(f"Input is empty. Start state: {get_state_name(current_state)} -> {'Accepted ✅' if accepted else 'Rejected ❌'}")
            return accepted, trace

        trace.append(f"Starting at state: {get_state_name(current_state)}")

        for step, symbol in enumerate(input_string, start=1):
            trace.append(f"\nStep {step}:")
            trace.append(f"  Current State: {get_state_name(current_state)}")
            trace.append(f"  Input Symbol: '{symbol}'")

            if symbol not in self.alphabet:
                trace.append(f"  ❌ Symbol '{symbol}' not in alphabet — Rejected")
                return False, trace

            if current_state in self.transitions and symbol in self.transitions[current_state]:
                next_state = self.transitions[current_state][symbol]
                trace.append(f"  Transition: δ({get_state_name(current_state)}, {symbol}) -> {get_state_name(next_state)}")
                current_state = next_state
                path.append(current_state)
            else:
                trace.append(f"  ❌ No transition for state {get_state_name(current_state)} with symbol '{symbol}' — Rejected")
                return False, trace

        accepted = current_state in self.final_states
        path_names = ' → '.join([get_state_name(s) for s in path])
        trace.append(f"\nFull Path: {path_names}")
        trace.append(f"Final State: {get_state_name(current_state)}")
        trace.append(f"Result: {'Accepted ✅' if accepted else 'Rejected ❌'}")

        return accepted, trace

def load_automaton_from_jff(filepath):
    """
    Parses a JFLAP .jff file and returns the components of the finite automaton,
    including a mapping of state IDs to state names.
    """
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()

        states = set()
        state_names = {}  # Dictionary to map state IDs to names
        initial_state = None
        final_states = set()
        transitions = {}
        alphabet = set()

        # Parse states and their names
        for state_tag in root.findall(".//state"):
            state_id = int(state_tag.get('id'))
            name = state_tag.get('name')
            states.add(state_id)
            state_names[state_id] = name
            if state_tag.find('initial') is not None:
                initial_state = state_id
            if state_tag.find('final') is not None:
                final_states.add(state_id)

        # Parse transitions
        for trans_tag in root.findall(".//transition"):
            from_state = int(trans_tag.find('from').text)
            to_state = int(trans_tag.find('to').text)
            read_symbol = trans_tag.find('read').text

            if read_symbol:
                alphabet.add(read_symbol)
                if from_state not in transitions:
                    transitions[from_state] = {}
                transitions[from_state][read_symbol] = to_state
        
        return states, alphabet, transitions, initial_state, final_states, state_names
    except FileNotFoundError:
        print(f"Error: JFLAP file not found at '{filepath}'")
        return None
    except ET.ParseError:
        print(f"Error: Could not parse XML from '{filepath}'. Make sure it's a valid JFLAP file.")
        return None

def process_csv_sequences(automaton, csv_path):
    """
    Reads sequences from a CSV file, converts them, and validates them
    against the loaded automaton.
    """
    symbol_map = {
        'Intro': 'i', 'Verse': 'v', 'Chorus': 'c', 'Bridge': 'b', 'Outro': 'o'
    }
    try:
        with open(csv_path, mode='r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            print("\n--- Processing Music Sequences from CSV ---")
            for row in reader:
                song_name = row.get('song_name', 'Unknown Song')
                sequence_str = row.get('sequence', '')
                
                words = sequence_str.split()
                input_symbols = "".join([symbol_map.get(word, '?') for word in words])
                accepted, _ = automaton.is_accepted(input_symbols)
                result = 'Accepted ✅' if accepted else 'Rejected ❌'
                print(f"'{song_name}': Sequence '{sequence_str}' ({input_symbols}) -> {result}")
            print("-----------------------------------------\n")
    except FileNotFoundError:
        print(f"Error: CSV file not found at '{csv_path}'")
    except Exception as e:
        print(f"An error occurred while processing the CSV file: {e}")

def main():
    """
    Main function to run the interactive command-line interface.
    """
    print("===================================================")
    print("🎵 TOC Project: Musical Sequence Automaton Validator 🎵")
    print("===================================================")

    jff_file = input("Enter the path to your JFLAP (.jff) file (default: music.jff): ")
    if not jff_file: jff_file = 'music.jff'

    automaton_data = load_automaton_from_jff(jff_file)
    if not automaton_data: return

    states, alphabet, transitions, initial_state, final_states, state_names = automaton_data
    automaton= FiniteAutomaton(states,alphabet,transitions,initial_state,final_states, state_names)
    
    print("\nAutomaton loaded successfully!")
    print(f"  States: { {k: v for k, v in sorted(state_names.items())} }")
    print(f"  Alphabet: {automaton.alphabet}")
    print(f"  Initial State: {state_names.get(automaton.initial_state)}")
    print(f"  Final States: { {state_names.get(s) for s in automaton.final_states} }")
    
    print("\n---------------------------------------------------")
    print("Enter a sequence using the alphabet, for example: ivcvco")
    print("Type 'csv' to process sequences from a .csv file.")
    print("Type 'quit' or 'exit' to stop.")
    print("---------------------------------------------------\n")

    while True:
        user_input = input("Enter sequence > ").strip().lower()

        if user_input in ['quit', 'exit']:
            print("Exiting. Goodbye!")
            break
        
        if user_input == 'csv':
            csv_file = input("Enter the path to the CSV file (default: telugu_music_sequences.csv): ")
            if not csv_file: csv_file = 'telugu_music_sequences.csv'
            process_csv_sequences(automaton, csv_file)
            continue
            
        if user_input:
            _, trace = automaton.is_accepted(user_input)
            print("\n--- Trace ---")
            for line in trace:
                print(line)
            print("-------------\n")
        else:
            print("Please enter a sequence to validate, or type 'quit' to exit.")

if __name__ == "__main__":
    main()
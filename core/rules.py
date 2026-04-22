def apply_rules(word: str) -> list[str]:
    """
    Applies mutation rules to a given word and returns a list of mutated words,
    including the original.
    """
    mutations = set()
    mutations.add(word)
    
    # 1. Case Swapping
    mutations.add(word.lower())
    mutations.add(word.upper())
    mutations.add(word.capitalize())
    
    # aDmIn / AdMiN (toggle case)
    toggle1 = "".join(c.upper() if i % 2 == 0 else c.lower() for i, c in enumerate(word))
    toggle2 = "".join(c.lower() if i % 2 == 0 else c.upper() for i, c in enumerate(word))
    mutations.add(toggle1)
    mutations.add(toggle2)
    
    # 2. L33t Speak
    leet_map = {'e': '3', 'a': '4', 'o': '0', 's': '5', 't': '7',
                'E': '3', 'A': '4', 'O': '0', 'S': '5', 'T': '7'}
    leet_word = "".join(leet_map.get(c, c) for c in word)
    mutations.add(leet_word)
    
    # 3. Reversing
    mutations.add(word[::-1])
    
    # 4. Appending/Prepending common suffixes/prefixes
    common_appends = ["123", "1", "12", "2023", "2024", "!", "@", "#"]
    
    # Create a copy of current mutations to append/prepend to
    current_mutations = list(mutations)
    for m in current_mutations:
        for app in common_appends:
            mutations.add(f"{m}{app}")
            mutations.add(f"{app}{m}")
            
    return list(mutations)

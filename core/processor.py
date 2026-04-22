import multiprocessing as mp
import time
from core.hasher import Hasher
from core.rules import apply_rules

def worker_task(chunk, target_hash, hash_type, found_event, result_queue, stats_queue):
    """
    Worker process that processes a chunk of words.
    """
    hasher = Hasher(hash_type)
    
    hashes_computed = 0
    start_time = time.time()
    
    for word in chunk:
        if found_event.is_set():
            break
            
        mutations = apply_rules(word)
        for mutated_word in mutations:
            hashes_computed += 1
            if hasher.check_password(mutated_word, target_hash):
                result_queue.put(mutated_word)
                found_event.set()
                break
                
        if found_event.is_set():
            break
            
    # Report back stats
    elapsed = time.time() - start_time
    stats_queue.put({
        'hashes_computed': hashes_computed,
        'elapsed': elapsed,
        'words_processed': len(chunk)
    })

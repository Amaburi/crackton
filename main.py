import argparse
import multiprocessing as mp
import mmap
import os
import time
import sys
from rich.live import Live

from utils.detector import detect_hash_type
from utils.checkpoint import load_checkpoint, save_checkpoint, clear_checkpoint
from core.processor import worker_task
from ui.dashboard import Dashboard

CHUNK_SIZE = 50_000  # Number of bytes to read per chunk

def get_next_chunk(mm, start_offset: int, chunk_size: int):
    """
    Reads a chunk of data from memory mapped file ensuring it ends at a newline.
    Returns (chunk_lines, new_offset).
    """
    if start_offset >= mm.size():
        return [], start_offset
        
    mm.seek(start_offset)
    data = mm.read(chunk_size)
    
    # Read until newline to ensure we don't cut words in half
    if start_offset + len(data) < mm.size():
        extra = mm.readline()
        data += extra
        
    new_offset = mm.tell()
    
    # Decode and split by newline
    words = data.decode('utf-8', errors='ignore').splitlines()
    # Filter out empty strings
    words = [w.strip() for w in words if w.strip()]
    return words, new_offset

def main():
    parser = argparse.ArgumentParser(description="Crackton - Multi-Core Password Recovery Tool")
    parser.add_argument("hash", help="The target hash to crack")
    parser.add_argument("wordlist", help="Path to the wordlist file")
    parser.add_argument("--cores", type=int, default=max(1, mp.cpu_count() - 1), help="Number of CPU cores to use")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.wordlist):
        print(f"Error: Wordlist '{args.wordlist}' not found.")
        sys.exit(1)
        
    hash_type = detect_hash_type(args.hash)
    if hash_type == "unknown":
        print("Error: Could not detect hash type.")
        sys.exit(1)
        
    print(f"[*] Detected Hash Type: {hash_type.upper()}")
    
    file_size = os.path.getsize(args.wordlist)
    start_offset = 0
    
    # Check for checkpoint
    checkpoint = load_checkpoint(args.hash)
    if checkpoint:
        print(f"[*] Found checkpoint. Resuming from offset {checkpoint['offset']}...")
        start_offset = checkpoint['offset']
    else:
        print("[*] Starting fresh attack...")
        
    manager = mp.Manager()
    found_event = manager.Event()
    result_queue = manager.Queue()
    stats_queue = manager.Queue()
    
    dashboard = Dashboard(args.hash, hash_type, file_size)
    dashboard.words_processed_size = start_offset
    
    pool = mp.Pool(processes=args.cores)
    
    try:
        with open(args.wordlist, "rb") as f:
            if file_size > 0:
                mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            else:
                print("Error: Wordlist is empty.")
                sys.exit(1)
                
            with Live(dashboard.generate_layout(), refresh_per_second=4) as live:
                offset = start_offset
                active_tasks = []
                
                while offset < file_size and not found_event.is_set():
                    # Keep workers busy
                    while len(active_tasks) < args.cores * 2 and offset < file_size:
                        words, new_offset = get_next_chunk(mm, offset, CHUNK_SIZE)
                        if not words:
                            break
                            
                        # Pass size of the chunk in bytes to stats for progress calculation
                        chunk_byte_size = new_offset - offset
                        
                        task = pool.apply_async(
                            worker_task, 
                            args=(words, args.hash, hash_type, found_event, result_queue, stats_queue)
                        )
                        active_tasks.append((task, chunk_byte_size))
                        offset = new_offset
                    
                    # Process stats
                    while not stats_queue.empty():
                        stat = stats_queue.get()
                        dashboard.update_stats(stat['hashes_computed'], 0) # Update speed
                        
                    # Clean up finished tasks and update progress
                    still_active = []
                    for task, size in active_tasks:
                        if task.ready():
                            dashboard.update_stats(0, size)
                        else:
                            still_active.append((task, size))
                    active_tasks = still_active
                    
                    live.update(dashboard.generate_layout())
                    time.sleep(0.1)
                
                # Wait for running tasks to finish or found_event to be set
                while active_tasks and not found_event.is_set():
                    still_active = []
                    for task, size in active_tasks:
                        if task.ready():
                            dashboard.update_stats(0, size)
                        else:
                            still_active.append((task, size))
                    active_tasks = still_active
                    
                    while not stats_queue.empty():
                        stat = stats_queue.get()
                        dashboard.update_stats(stat['hashes_computed'], 0)
                        
                    live.update(dashboard.generate_layout())
                    time.sleep(0.1)
                
                if found_event.is_set():
                    # Process remaining stats
                    while not stats_queue.empty():
                        stat = stats_queue.get()
                        dashboard.update_stats(stat['hashes_computed'], 0)
                        
                    password = result_queue.get()
                    dashboard.set_found(password)
                    live.update(dashboard.generate_layout())
                    clear_checkpoint()
                else:
                    # Completed but not found
                    # Flush remaining stats
                    while not stats_queue.empty():
                        stat = stats_queue.get()
                        dashboard.update_stats(stat['hashes_computed'], 0)
                        
                    dashboard.set_failed()
                    live.update(dashboard.generate_layout())
                    clear_checkpoint() # Wordlist exhausted, no need for checkpoint
                    
            mm.close()
            
    except KeyboardInterrupt:
        print("\n[*] Interrupted by user. Saving checkpoint...")
        found_event.set() # Stop workers
        save_checkpoint(args.hash, offset, args.wordlist)
        print("[*] Checkpoint saved. Exiting.")
        
    pool.terminate()
    pool.join()

if __name__ == "__main__":
    main()

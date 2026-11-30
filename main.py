import pygame
import random
import time
import csv
import os

object_count = 50
max_speed = 150
sample_frames = 500
seed = 2022105597
target_fps = 60
fixed_dt = 1/60
screen_width = 800
screen_height = 600
object_width = 30
object_height = 30

mode_list = ["BF", "BSAP", "ISAP", "IBSAP", "ALL"]
mode = mode_list[4]

def create_objects(objects):
    for i in range (object_count):
            objects.append({
                "id" : i,
                "x" : random.randint(1,screen_width - object_width),
                "y" : random.randint(1,screen_height - object_height),
                "width" : object_width,
                "height" : object_height,
                "vx" : random.randint(-max_speed, max_speed),
                "vy" : random.randint(-max_speed, max_speed),
            })

def update_objects(objects, dt, screen_width, screen_height):
    for obj in objects:
        obj["x"] += obj["vx"] * dt
        obj["y"] += obj["vy"] * dt

        if (obj["x"] < 0):
                obj["x"] = 0
                obj["vx"] *= -1
        elif (obj["x"] + obj["width"] > screen_width):
            obj["x"] = screen_width - obj["width"]
            obj["vx"] *= -1

        if (obj["y"] < 0):
            obj["y"] = 0
            obj["vy"] *= -1
        elif (obj["y"] + obj["height"] > screen_height):
            obj["y"] = screen_height - obj["height"]
            obj["vy"] *= -1

def brute_force(objects, collision_set, collision_pairs):
    collision_set.clear()
    collision_pairs.clear()
    check_count = 0
    for i in range (len(objects)):
        for j in range(i + 1, len(objects)):
            obj1 = objects[i]
            obj2 = objects[j]
            is_colliding = check_aabb_collision(objects[i], objects[j])
            check_count += 1
            if (is_colliding == True):
                collision_set.add(obj1["id"])
                collision_set.add(obj2["id"])
                collision_pairs.add((obj1["id"], obj2["id"]))
    return check_count

def check_aabb_collision(A, B):
    if A["x"] + A["width"] >= B["x"] and A["x"] <= B["x"] + B["width"]:
        if A["y"] + A["height"] >= B["y"] and A["y"] <= B["y"] + B["height"]:
            return True
    return False

def basic_sap(objects, collision_set_bsap, collision_pairs_bsap):
    ## endpoint 생성
    endpoints_bsap = []
    t0 = time.perf_counter()
    for obj in objects:
        endpoints_bsap.append({
            "id" : obj["id"],
            "x" : obj["x"],
            "is_min" : True
        })
        endpoints_bsap.append({
            "id" : obj["id"],
            "x" : obj["x"] + obj["width"],
            "is_min" : False
        })

    ## 정렬
    t1 = time.perf_counter()
    endpoints_bsap.sort(key=lambda obj: (obj["x"], not obj["is_min"]))
    ## sweep 및 충돌 판정
    t2 = time.perf_counter()
    check_count = sweep(endpoints_bsap, objects, collision_set_bsap, collision_pairs_bsap)
    t3 = time.perf_counter()
    return check_count, t0, t1, t2, t3

def incremental_sap(endpoints_isap, objects, collision_set_isap, collision_pairs_isap):
    swap_count = 0
    ## endpoint 갱신
    t0 = time.perf_counter()
    for p in endpoints_isap:
        obj_id = p["id"]
        if p["is_min"] == True:
            p["x"] = objects[obj_id]["x"]
        else:
            p["x"] = objects[obj_id]["x"] + objects[obj_id]["width"]

    ## 정렬
    t1 = time.perf_counter()
    for i in range(1, len(endpoints_isap)):
        while (endpoints_isap[i]["x"], not endpoints_isap[i]["is_min"]) < (endpoints_isap[i-1]["x"], not endpoints_isap[i-1]["is_min"]):
            endpoints_isap[i], endpoints_isap[i-1] = endpoints_isap[i-1], endpoints_isap[i]
            swap_count += 1
            i -= 1
            if i == 0: break
    ## sweep 및 충돌 판정
    t2 = time.perf_counter()
    check_count = sweep(endpoints_isap, objects, collision_set_isap, collision_pairs_isap)
    t3 = time.perf_counter()
    return check_count, swap_count, t0, t1, t2, t3

## 추가
def incremental_builtin_sap(endpoints_ibsap, objects, collision_set_ibsap, collision_pairs_ibsap):
    ## endpoint 갱신
    t0 = time.perf_counter()
    for p in endpoints_ibsap:
        obj_id = p["id"]
        if p["is_min"] == True:
            p["x"] = objects[obj_id]["x"]
        else:
            p["x"] = objects[obj_id]["x"] + objects[obj_id]["width"]

    ## 정렬
    t1 = time.perf_counter()
    endpoints_ibsap.sort(key=lambda obj: (obj["x"], not obj["is_min"]))
    ## sweep 및 충돌 판정
    t2 = time.perf_counter()
    check_count = sweep(endpoints_ibsap, objects, collision_set_ibsap, collision_pairs_ibsap)
    t3 = time.perf_counter()
    return check_count, t0, t1, t2, t3

def sweep(endpoints, objects, collision_set_sap, collision_pairs_sap):
    active_set = set()
    candidate_pairs = set()

    for p in endpoints:
        if (p["is_min"] == False):
            active_set.remove(p["id"])
        else:
            for a in active_set:
                b = p["id"]
                candidate_pairs.add((min(a, b), max(a, b)))
            active_set.add(p["id"])

    for id1, id2 in candidate_pairs:
        obj1 = objects[id1]
        obj2 = objects[id2]
        if obj1["y"] + obj1["height"] >= obj2["y"] and obj1["y"] <= obj2["y"] + obj2["height"]:
            collision_set_sap.add(id1)
            collision_set_sap.add(id2)
            collision_pairs_sap.add((id1, id2))

    return len(candidate_pairs)

def render_objects(screen, objects, collision_set):
    for obj in objects:
        if obj["id"] in collision_set:
            pygame.draw.rect(screen, (255, 0, 0), (obj["x"], obj["y"], obj["width"], obj["height"]))
        else:
            pygame.draw.rect(screen, (0, 0, 255), (obj["x"], obj["y"], obj["width"], obj["height"]))

def calculate_average(metrics):
    result = {}
    for key, values in metrics.items():
        average = sum(values) / len(values)
        if key.endswith("_time"):
            average *= 1000
        result[key] = average
    return result

def main():
    ## 초기세팅
    pygame.init()

    objects = []
    endpoints_isap = []
    endpoints_ibsap = []

    metrics_bf = {
        "total_time": [],
        "check_count": []
    }

    metrics_bsap = {
        "total_time": [],
        "check_count": [],
        "build_time": [],
        "sort_time": [],
        "sweep_time": []
    }

    metrics_isap = {
        "total_time": [],
        "check_count": [],
        "update_time": [],
        "sort_time": [],
        "sweep_time": [],
        "swap_count": []
    }

    metrics_ibsap = {
            "total_time": [],
            "check_count": [],
            "update_time": [],
            "sort_time": [],
            "sweep_time": []
        }
    
    random.seed(seed)
    screen = pygame.display.set_mode((screen_width, screen_height))

    create_objects(objects)
    clock = pygame.time.Clock()

    for obj in objects:
        if mode in ("ISAP", "ALL"):
            endpoints_isap.append({
                "id" : obj["id"],
                "x" : obj["x"],
                "is_min" : True
            })
            endpoints_isap.append({
                "id" : obj["id"],
                "x" : obj["x"] + obj["width"],
                "is_min" : False
            })
        if mode in ("IBSAP", "ALL"):
            endpoints_ibsap.append({
                "id" : obj["id"],
                "x" : obj["x"],
                "is_min" : True
            })
            endpoints_ibsap.append({
                "id" : obj["id"],
                "x" : obj["x"] + obj["width"],
                "is_min" : False
            })

    if mode in ("ISAP", "ALL"):
        endpoints_isap.sort(key=lambda obj: (obj["x"], not obj["is_min"]))
    if mode in ("IBSAP", "ALL"):
        endpoints_ibsap.sort(key=lambda obj: (obj["x"], not obj["is_min"]))

## 게임 루프
    is_loop = True
    frame_count = 0

    while is_loop and frame_count < sample_frames:
        for event in pygame.event.get():
           if event.type == pygame.QUIT:
               is_loop = False

        if is_loop:
            frame_count += 1
            ## 초기화
            collision_set_bf = set()
            collision_pairs_bf = set()

            collision_set_bsap = set()
            collision_pairs_bsap = set()

            collision_set_isap = set()
            collision_pairs_isap = set()

            collision_set_ibsap = set()
            collision_pairs_ibsap = set()

            screen.fill((0, 0, 0))
            clock.tick(target_fps)
            update_objects(objects, fixed_dt, screen_width, screen_height)

            ## 충돌검사
            if mode in ("BF", "ALL"):
                start = time.perf_counter()
                check_count_bf = brute_force(objects, collision_set_bf, collision_pairs_bf)
                end = time.perf_counter()
                metrics_bf["total_time"].append(end - start)
                metrics_bf["check_count"].append(check_count_bf)

            if mode in ("BSAP", "ALL"):
                start = time.perf_counter()
                check_count_bsap, t0, t1, t2, t3 = basic_sap(objects, collision_set_bsap, collision_pairs_bsap)
                end = time.perf_counter()
                metrics_bsap["total_time"].append(end - start)
                metrics_bsap["check_count"].append(check_count_bsap)
                metrics_bsap["build_time"].append(t1 - t0)
                metrics_bsap["sort_time"].append(t2 - t1)
                metrics_bsap["sweep_time"].append(t3 - t2)

            if mode in ("ISAP", "ALL"):
                start = time.perf_counter()
                check_count, swap_count, t0, t1, t2, t3 = incremental_sap(endpoints_isap, objects, collision_set_isap, collision_pairs_isap)
                end = time.perf_counter()
                metrics_isap["total_time"].append(end - start)
                metrics_isap["check_count"].append(check_count)
                metrics_isap["update_time"].append(t1 - t0)
                metrics_isap["sort_time"].append(t2 - t1)
                metrics_isap["sweep_time"].append(t3 - t2)
                metrics_isap["swap_count"].append(swap_count)

            if mode in ("IBSAP", "ALL"):
                start = time.perf_counter()
                check_count, t0, t1, t2, t3 = incremental_builtin_sap(endpoints_ibsap, objects, collision_set_ibsap, collision_pairs_ibsap)
                end = time.perf_counter()
                metrics_ibsap["total_time"].append(end - start)
                metrics_ibsap["check_count"].append(check_count)
                metrics_ibsap["update_time"].append(t1 - t0)
                metrics_ibsap["sort_time"].append(t2 - t1)
                metrics_ibsap["sweep_time"].append(t3 - t2)

            if mode == "ALL":
                print(collision_pairs_bf == collision_pairs_bsap == collision_pairs_isap == collision_pairs_ibsap)


            ## 색상 결정

            collision_set_dict = {
                "BF": collision_set_bf,
                "BSAP": collision_set_bsap,
                "ISAP": collision_set_isap,
                "IBSAP": collision_set_ibsap,
                "ALL" : collision_set_ibsap
            }
            collision_set = collision_set_dict[mode]
            render_objects(screen, objects, collision_set)
            
            pygame.display.flip()

    averages_bf = dict.fromkeys([
        "total_time", "check_count"
    ])

    averages_bsap = dict.fromkeys([
        "total_time", "check_count", "build_time", "sort_time", "sweep_time"
    ])

    averages_isap = dict.fromkeys([
        "total_time", "check_count", "update_time", "sort_time", "sweep_time", "swap_count"
    ])

    averages_ibsap = dict.fromkeys([
        "total_time", "check_count", "update_time", "sort_time", "sweep_time"
    ])

    print(f"Frame Count     : {frame_count}")
    if mode in ("BF", "ALL"):
        averages_bf.update(calculate_average(metrics_bf))
        print("---bf---")
        print(f"Total Time      : {averages_bf['total_time']:.4f} ms")
        print(f"Check Count     : {averages_bf['check_count']:.2f}")

    if mode in ("BSAP", "ALL"):
        averages_bsap.update(calculate_average(metrics_bsap))
        print("---bsap---")
        print(f"Total Time      : {averages_bsap['total_time']:.4f} ms")
        print(f"Check Count     : {averages_bsap['check_count']:.2f}")
        print(f"Endpoint Build  : {averages_bsap['build_time']:.4f} ms")
        print(f"Sorting         : {averages_bsap['sort_time']:.4f} ms")
        print(f"Sweep           : {averages_bsap['sweep_time']:.4f} ms")

    if mode in ("ISAP", "ALL"):
        averages_isap.update(calculate_average(metrics_isap))
        print("---isap---")
        print(f"Total Time      : {averages_isap['total_time']:.4f} ms")
        print(f"Check Count     : {averages_isap['check_count']:.2f}")
        print(f"Endpoint Update : {averages_isap['update_time']:.4f} ms")
        print(f"Sorting         : {averages_isap['sort_time']:.4f} ms")
        print(f"Sweep           : {averages_isap['sweep_time']:.4f} ms")
        print(f"Swap Count      : {averages_isap['swap_count']:.2f}")

    if mode in ("IBSAP", "ALL"):
        averages_ibsap.update(calculate_average(metrics_ibsap))
        print("---ibsap---")
        print(f"Total Time      : {averages_ibsap['total_time']:.4f} ms")
        print(f"Check Count     : {averages_ibsap['check_count']:.2f}")
        print(f"Endpoint Update : {averages_ibsap['update_time']:.4f} ms")
        print(f"Sorting         : {averages_ibsap['sort_time']:.4f} ms")
        print(f"Sweep           : {averages_ibsap['sweep_time']:.4f} ms")

    is_csv_exist = os.path.exists("final_result.csv")
    with open("final_result.csv", "a", newline="") as f:
        writer = csv.writer(f)
        if is_csv_exist == False or os.path.getsize("final_result.csv") == 0: 
            writer.writerow([
                "mode", "object_count", "max_speed", "frame_count", "seed",
                "bf_total_time_ms", "bf_check_count",
                "bsap_total_time_ms", "bsap_check_count", "bsap_build_time_ms", "bsap_sort_time_ms", "bsap_sweep_time_ms",
                "isap_total_time_ms", "isap_check_count", "isap_update_time_ms", "isap_sort_time_ms", "isap_sweep_time_ms", "isap_swap_count",
                "ibsap_total_time_ms", "ibsap_check_count", "ibsap_update_time_ms", "ibsap_sort_time_ms", "ibsap_sweep_time_ms"
            ]) 
        
        writer.writerow([mode, object_count, max_speed, frame_count, seed]
                         + list(averages_bf.values()) + list(averages_bsap.values()) + list(averages_isap.values()) + list(averages_ibsap.values()))

    print(os.path.abspath("final_result.csv"))
    pygame.quit()

if __name__ == "__main__":
    main()

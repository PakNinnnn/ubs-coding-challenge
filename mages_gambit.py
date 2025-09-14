def calculate_time(data):
    results = []
    for item in data:
        intel = item['intel']
        reserve = item['reserve']
        stamina = item['stamina']
        
        time = 0
        current_mana = reserve
        current_stamina = stamina
        last_front = None
        
        for attack in intel:
            front, cost = attack
            while current_mana < cost or current_stamina < 1:
                time += 10
                current_mana = reserve
                current_stamina = stamina
                last_front = None
            
            if last_front != front:
                time += 10
                
            current_mana -= cost
            current_stamina -= 1
            last_front = front
        
        time += 10
        results.append({"time": time})
    
    return results
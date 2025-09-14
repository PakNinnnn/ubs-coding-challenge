def trading_bot(data):
    if not data or not isinstance(data, list):
        return [], 400

    events = []
    for event in data:
        id = event['id']
        previous_candles = event['previous_candles']
        observation_candles = event['observation_candles']
        
        entry_price = observation_candles[0]['close']
        last_obs_close = observation_candles[-1]['close']
        change_pct = (last_obs_close - entry_price) / entry_price
        
        prev_volume = sum(c['volume'] for c in previous_candles)
        obs_volume = sum(c['volume'] for c in observation_candles)
        if prev_volume == 0:
            volume_ratio = 1.0
        else:
            volume_ratio = obs_volume / prev_volume
        
        confidence = abs(change_pct) * volume_ratio
        decision = 'LONG' if change_pct > 0 else 'SHORT'
        
        events.append({
            'id': id,
            'decision': decision,
            'confidence': confidence
        })
    
    events.sort(key=lambda x: x['confidence'], reverse=True)
    selected_events = events[:50]
    output = [{'id': e['id'], 'decision': e['decision']} for e in selected_events]
    
    return output
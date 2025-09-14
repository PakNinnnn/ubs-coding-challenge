import math
import json

def dist(cust, concert):
	dx = abs(cust[0] - concert[0])
	dy = abs(cust[1] - concert[1])
	

	distance = (dx + dy)
 
	points = 30 - 5 * abs(distance - 2)

	return max(0, points)	


def get_best_concerts(payload):
		customers = payload["customers"]
		concerts = payload["concerts"]
		priority = payload.get("priority", {})

		concert_lookup = {c["name"]: c for c in concerts}

		result = {}
		for customer in customers:
				best_score = -1
				best_concert = None
				for concert in concerts:
						score = 0

						if customer.get("vip_status", False):
								score += 100

						cc = customer.get("credit_card", "") 
						if cc in priority and priority[cc] == concert["name"]: 
								score += 50

						customer_loc = customer.get("location", [0,0])
						concert_loc = concert.get("booking_center_location", [0,0])

						score += dist(customer_loc, concert_loc)
						print(f"Customer location: {customer_loc}, Concert location: {concert_loc}, Distance points: {dist(customer_loc, concert_loc)}")
      
						print(f"Customer {customer['name']} to concert {concert['name']} score: {score}")

						if score > best_score:
								best_score = score
								best_concert = concert["name"]
				result[customer["name"]] = best_concert
				print(f"Customer {customer['name']} assigned to concert {best_concert} with score {best_score}")
		print(result)
		return result
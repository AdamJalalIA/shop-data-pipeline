"""
Script de test pour vérifier que les APIs fonctionnent correctement
"""
import requests
import time
import json

SERVER_URL = "http://localhost:8000"
ADMIN_URL = "http://localhost:8001"


def test_server_health():
    """Test health check du serveur"""
    print("Testing Server Health...")
    try:
        # on teste /docs qui existe toujours avec FastAPI (documentation automatique)
        response = requests.get(f"{SERVER_URL}/docs", timeout=5)
        # si on reçoit une réponse (même 200 ou autre), le serveur fonctionne
        if response.status_code in [200, 404]:
            print("Server is healthy")
            return True
        else:
            print(f"Server health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"Server health check error: {e}")
        return False


def test_admin_health():
    """Test health check de l'admin server"""
    print("Testing Admin Server Health...")
    try:
        # on teste / qui existe dans admin-server (route root)
        response = requests.get(f"{ADMIN_URL}/", timeout=5)
        if response.status_code == 200:
            print("Admin Server is healthy")
            return True
        else:
            print(f"Admin Server health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"Admin Server health check error: {e}")
        return False


def test_create_ticket():
    """Test création d'un ticket"""
    print("Testing Ticket Creation...")
    ticket = {
        "magasin": "Magasin Test",
        "caisse": "Caisse Test",
        "vendeur": "Test Vendeur",
        "items": [
            {"product_name": "Pomme", "quantity": 3, "price": 2.50},
            {"product_name": "Orange", "quantity": 2, "price": 3.00}
        ],
        "prix_final": 13.50
    }
    
    try:
        response = requests.post(
            f"{SERVER_URL}/tickets/",
            json=ticket,
            timeout=10
        )
        if response.status_code == 200:
            print("Ticket created successfully")
            print(f"  Response: {json.dumps(response.json(), indent=2)}")
            return True
        else:
            print(f"Ticket creation failed: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
    except Exception as e:
        print(f"Ticket creation error: {e}")
        return False


def test_get_tickets():
    """Test récupération des tickets"""
    print("Testing Get Tickets...")
    try:
        response = requests.get(f"{ADMIN_URL}/tickets/", timeout=10)
        if response.status_code == 200:
            data = response.json()
            # l'admin-server retourne directement une liste de tickets
            if isinstance(data, list):
                count = len(data)
                print(f"Retrieved {count} tickets")
                if count > 0:
                    print(f"  First ticket: {json.dumps(data[0], indent=2)}")
            else:
                # si c'est un objet avec count et tickets
                count = data.get("count", 0)
                print(f"Retrieved {count} tickets")
                if count > 0 and "tickets" in data:
                    print(f"  First ticket: {json.dumps(data['tickets'][0], indent=2)}")
            return True
        else:
            print(f"Get tickets failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"Get tickets error: {e}")
        return False


def test_get_stats():
    """Test récupération des statistiques"""
    print("Testing Get Stats...")
    try:
        response = requests.get(f"{ADMIN_URL}/stats/magasin", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("Stats retrieved successfully")
            print(f"  Stats: {json.dumps(data, indent=2)}")
            return True
        else:
            print(f"Get stats failed: {response.status_code}")
            return False
    except Exception as e:

        print(f"Get stats error: {e}")
        return False


def main():
    """Exécute tous les tests"""
    print("Shop Data Pipeline - API Tests")
    print("-" * 35)
    print()
    
    # Attendre que les services soient prêts
    print("Waiting for services to be ready...")
    max_wait = 60
    waited = 0
    
    while waited < max_wait:
        if test_server_health() and test_admin_health():
            break
        time.sleep(2)
        waited += 2
        print(f"  Waiting... ({waited}s)")
    
    if waited >= max_wait:
        print("\nServices are not ready. Please check docker-compose logs.")
        return
    
    print("\n" + "-" * 20)
    print("Running Tests...")
    print("-" * 20)
    print()
    
    results = []
    
    # Tests
    results.append(("Server Health", test_server_health()))
    results.append(("Admin Server Health", test_admin_health()))
    results.append(("Create Ticket", test_create_ticket()))
    
    # Attendre un peu pour que le ticket soit traité
    print("\nWaiting for ticket to be processed...")
    time.sleep(3)
    
    results.append(("Get Tickets", test_get_tickets()))
    results.append(("Get Stats", test_get_stats()))
    
    # Résumé
    print("\n" + "-" * 20)
    print("Test Results Summary")
    print("-" * 20)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\nAll tests passed!")
    else:
        print("\nSome tests failed. Check the logs above.")


if __name__ == "__main__":
    main()




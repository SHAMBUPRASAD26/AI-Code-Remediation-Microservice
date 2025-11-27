import time
import json
import httpx


BASE_URL = "http://127.0.0.1:8000/local_fix"


def run_test_case(payload: dict) -> None:
    print("=" * 80)
    print("Request:")
    print(json.dumps(payload, indent=2))

    start = time.time()
    response = httpx.post(BASE_URL, json=payload, timeout=600.0)
    elapsed_ms = int((time.time() - start) * 1000)

    print(f"\nHTTP status: {response.status_code}")
    if response.status_code != 200:
        print("Error:", response.text)
        return

    data = response.json()
    print("\nResponse:")
    print(json.dumps(data, indent=2))
    print(f"\nMeasured client-side latency: {elapsed_ms} ms")


def main():
    test_cases = [
        {
            "language": "java",
            "cwe": "CWE-89",
            "code": """
public void doLogin(Connection conn, String username, String password) throws SQLException {
    Statement stmt = conn.createStatement();
    String query = "SELECT * FROM users WHERE username = '" + username +
                   "' AND password = '" + password + "'";
    ResultSet rs = stmt.executeQuery(query);
    // ...
}
""",
        },
        {
            "language": "python",
            "cwe": "CWE-798",
            "code": """
API_KEY = "hard-coded-secret-key"

def get_client():
    return SomeClient(api_key=API_KEY)
""",
        },
        {
            "language": "javascript",
            "cwe": "CWE-79",
            "code": """
const userInput = location.hash.substring(1);
document.getElementById('output').innerHTML = "Hello " + userInput;
""",
        },
    ]

    for payload in test_cases:
        run_test_case(payload)


if __name__ == "__main__":
    main()

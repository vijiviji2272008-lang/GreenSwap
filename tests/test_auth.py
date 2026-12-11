from authentication import hash_password, verify_password

def test_password_hash_roundtrip():
    hashed = hash_password("correct horse battery")
    assert verify_password("correct horse battery", hashed)
    assert not verify_password("wrong password", hashed)

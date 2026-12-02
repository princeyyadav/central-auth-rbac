from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)



if __name__ == "__main__":
    password = "my-secret-password"
    hashed_password = hash_password(password)

    print(hashed_password)
    print(verify_password(password, hashed_password))
    print(verify_password("wrong-password", hashed_password))
    print(hash_password(password)) # hashed password is different for same password due to random salt
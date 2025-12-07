from pwdlib import PasswordHash


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("password")
    args = parser.parse_args()
    password_hash = PasswordHash.recommended()
    print(password_hash.hash(args.password))


if __name__ == "__main__":
    main()

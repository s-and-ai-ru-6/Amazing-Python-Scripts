# <b>Automate Facebook bot</b>

[![forthebadge](https://forthebadge.com/images/badges/made-with-python.svg)](https://forthebadge.com)

## Automate Facebook bot Functionalities : 🚀

- On running the script it posts your message in the groups whose id is given by the user

## Automate Facebook bot Instructions: 👨🏻‍💻

### Step 1:

    Open Termnial 💻

### Step 2:

    Locate to the directory where python file is located 📂

### Step 3:

    Run the command: python script.py/python3 script.py 🧐

### Step 4:

    Sit back and Relax. Let the Script do the Job. ☕

### Requirements

    - pyautogui
    - time
    
## Author
   
   Amit Kumar Mishra

## Safe executable example

This example runs `FacebookLogin` with a fake WebDriver, so it records the
form flow without opening a browser or contacting Facebook. It uses no group
IDs and cannot post to a group.

Run from the repository root:

```python
from runpy import run_path

demonstrate_login = run_path("work/R29-T057/example.py")["demonstrate_login"]
print(demonstrate_login("learner@example.test", "example-only"))
```

Expected output:

```text
['navigate:https://www.facebook.com/login.php', 'email:learner@example.test', 'password:example-only', 'click:loginbutton']
```

The trace shows the intermediate form inputs and final button action. Do not
put real credentials in this example.


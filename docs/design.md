# Solution Design: Login

## Flowchart

![Flowchart of the login process](login-flowchart.png)

## Pseudocode

    START
        SET attempts = 0
        WHILE attempts < 3
            INPUT username
            INPUT password
            FIND the user with that username in the database
            HASH the entered password using that user's stored salt
            IF the user exists AND the hash matches the stored hash THEN
                DISPLAY welcome message
                IF role is "student" THEN
                    SHOW the student menu
                ELSE IF role is "lecturer" THEN
                    SHOW the lecturer menu
                ELSE
                    SHOW the administrator menu
                END IF
                STOP
            ELSE
                attempts = attempts + 1
                DISPLAY "Invalid username or password"
            END IF
        END WHILE
        DISPLAY "Too many failed attempts. Access denied."
    END
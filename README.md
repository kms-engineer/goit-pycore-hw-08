# Command line Assistant Bot

A command-line assistant for managing contacts and birthdays.

## Quick Start

```bash
python3 main.py
```

## Available Commands

### Contact Management
| Command | Usage | Description |
|---------|-------|-------------|
| `add` | `add <name> <phone>` | Add new contact or phone to existing contact |
| `change` | `change <name> <old_phone> <new_phone>` | Update contact's phone number |
| `phone` | `phone <name>` | Show contact's phone number(s) |
| `all` | `all` | Show all contacts |

### Birthday Management
| Command | Usage | Description |
|---------|-------|-------------|
| `add-birthday` | `add-birthday <name> <DD.MM.YYYY>` | Add birthday to contact |
| `show-birthday` | `show-birthday <name>` | Show contact's birthday |
| `birthdays` | `birthdays` | Show upcoming birthdays (next 7 days) |

### File Operations
| Command | Usage | Description |
|---------|-------|-------------|
| `save` | `save <filename>` | Save address book to custom file |
| `load` | `load <filename>` | Load address book from custom file |

### General
| Command | Usage | Description |
|---------|-------|-------------|
| `hello` | `hello` | Show greeting |
| `close/exit` | `close` or `exit` | Save and exit the bot |

## Phone Number Format

- Accepts various formats: `1234567890`, `(123) 456-7890`, `123-456-7890`
- Automatically normalizes to 10 digits
- Validates exactly 10 digits after normalization

## Birthday Format

- Required format: `DD.MM.YYYY` (e.g., `25.12.1990`)
- Handles leap years correctly
- Weekend birthdays moved to following Monday for celebrations

## Data Persistence

### Automatic Saving
- Address book is **automatically loaded** on startup from `data/addressbook.pkl`
- Address book is **automatically saved** on exit (both normal exit and Ctrl+C)
- Data is stored in the `data/` directory

### Manual File Operations
- **Save**: Use `save <filename>` to save to a custom file (e.g., `save backup`)
  - Filename is provided without extension (`.pkl` is added automatically)
  - Saved to `data/<filename>.pkl`
- **Load**: Use `load <filename>` to load from a custom file (e.g., `load backup`)
  - Replaces current address book data with loaded data
  - Subsequent auto-saves will use the loaded filename

### Filename Requirements
- Only letters, digits, hyphens (-), underscores (_), and dots (.) allowed
- Maximum 100 characters
- Cannot start with a dot (`.`)
- Cannot contain `..` or directory paths
- Reserved name: `addressbook` (cannot be used for manual save/load)

### File Security
- All saved files have permissions set to `0600` (owner read/write only)
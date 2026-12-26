"""Rule-based NLP, counting and order verification. No ROS, so it can be unit tested."""
import re

PRODUCTS = ('bottle', 'cup', 'apple', 'banana', 'orange')
NUMBERS = {w: i for i, w in enumerate(
    'zero one two three four five six seven eight nine ten'.split())}
NUMBERS.update({'a': 1, 'an': 1})
FILLER = {'add', 'and', 'please', 'i', 'want', 'need', 'order', 'of', 'the', 'also', 'plus'}
COMMANDS = {
    'confirm': ('confirm', 'yes', 'correct', 'confirm order', 'yes confirm'),
    'check': ('check', 'check again', 'verify', 'check order', 'verify order'),
    'cancel': ('cancel', 'no', 'cancel order', 'new order', 'clear order'),
}


def parse_command(text):
    """Return (intent, order). intent: confirm, check, cancel, order or invalid."""
    words = re.sub(r'[^a-z0-9 ]', ' ', text.lower()).split()
    phrase = ' '.join(words)
    for intent, phrases in COMMANDS.items():
        if phrase in phrases:
            return intent, {}
    order, quantity = {}, None
    for word in words:
        singular = word[:-1] if word.endswith('s') else word
        if word.isdigit() or word in NUMBERS:
            if quantity is not None:
                return 'invalid', {}
            quantity = int(word) if word.isdigit() else NUMBERS[word]
        elif singular in PRODUCTS and quantity:
            order[singular] = order.get(singular, 0) + quantity
            quantity = None
        elif word not in FILLER or quantity is not None:
            return 'invalid', {}   # unknown product or missing quantity
    if not order or quantity is not None:
        return 'invalid', {}
    return 'order', order


def count_labels(labels):
    counts = {}
    for label in labels:
        if label in PRODUCTS:
            counts[label] = counts.get(label, 0) + 1
    return counts


def describe(items):
    """{'bottle': 2, 'apple': 1} -> 'two bottles and one apple'"""
    names = {v: k for k, v in NUMBERS.items() if len(k) > 2}
    parts = ['%s %s%s' % (names.get(n, n), p, '' if n == 1 else 's')
             for p, n in items.items()]
    return ' and '.join(parts)


def verify(expected, detected):
    """Return (approved, missing, excess, spoken message)."""
    missing = {p: n - detected.get(p, 0) for p, n in expected.items()
               if n > detected.get(p, 0)}
    excess = {p: n - expected.get(p, 0) for p, n in detected.items()
              if n > expected.get(p, 0)}
    if not missing and not excess:
        return True, {}, {}, 'Order verified successfully. Ready for packing.'
    actions = []
    discrepancies = []
    if excess:
        discrepancies.append('Excess: %s.' % describe(excess))
        actions.append('remove ' + describe(excess))
    if missing:
        discrepancies.append('Missing: %s.' % describe(missing))
        actions.append('add ' + describe(missing))
    expected_items = describe(expected) or 'no items'
    detected_items = describe(detected) or 'no recognized items'
    message = ('Expected: %s; detected: %s. %s Please %s. Then say check again.'
               % (expected_items, detected_items, ' '.join(discrepancies),
                  ', and '.join(actions)))
    return False, missing, excess, message

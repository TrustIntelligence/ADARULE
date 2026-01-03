import spot
from Global import *
import time
def spot_equivalent (
    left : str,
    right : str
) -> bool:
    try:
        if not isinstance(left, spot.formula):
            left = spot.formula(left)

        if not isinstance(right, spot.formula):
            right = spot.formula(right)

        ans = spot.are_equivalent(left, right)
        return ans
    except Exception as e:
        print(f"Error occurred in spot_equivalent: {e}")
        return False

if __name__ == "__main__":
    prompt = "Every a is eventually followed by a e.   translate it to ltl"
    # try:
    response = Gemini_model.generate_content(prompt)
    ans = "G(a->Fe)"

    print(response.text)
    print("Equivalent" if spot_equivalent(response, ans) else "Not equivalent")
    # except Exception as e:
    #     print("Error! retry after for 30 seconds...")
    #     time.sleep(30)
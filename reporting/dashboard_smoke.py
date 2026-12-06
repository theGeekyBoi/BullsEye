"""Exercise both report dashboards against the saved real results."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]


def main():
    original=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=180).run()
    assert not original.exception
    original.sidebar.selectbox[0].set_value('validation').run()
    assert not original.exception
    original.sidebar.selectbox[2].set_value('META').run()
    assert not original.exception
    print('Original dashboard: test, validation, and company selection passed')
    improved=AppTest.from_file(str(ROOT/'dashboard/improvement.py'),default_timeout=180).run()
    assert not improved.exception
    improved.sidebar.selectbox[1].set_value('later_confirmation').run()
    assert not improved.exception
    improved.sidebar.selectbox[0].set_value('robust_primary').run()
    assert not improved.exception
    improved.sidebar.selectbox[3].set_value('META').run()
    assert not improved.exception
    print('Improvement dashboard: both periods, both candidates, and company selection passed')


if __name__=='__main__': main()

# -*- coding: utf-8 -*-
"""기록 CSV를 분석하고 항목별 합계를 새 CSV 파일로 저장한다."""

import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    try:
        with open(경로, encoding="utf-8") as f:
            for 행 in csv.DictReader(f):
                행들.append(행)
    except (OSError, UnicodeError, csv.Error):
        return []
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 제외하고 (날짜, 분류, 수치) 목록을 만든다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값.replace(",", ""))
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """거래를 한 번씩 읽으면서 분류별 합계, 건수, 최댓값을 구한다."""
    합계 = {}
    건수 = {}
    최대 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 합계:
            합계[분류] = 0
            건수[분류] = 0
            최대[분류] = 값

        합계[분류] += 값
        건수[분류] += 1

        if 값 > 최대[분류]:
            최대[분류] = 값

    return 합계, 건수, 최대


def 합계_저장하기(합계):
    """가계부 항목별 합계를 금액이 큰 순서대로 새 CSV에 저장한다."""
    파일명 = "가계부_항목별합계.csv"

    with open(파일명, "w", encoding="utf-8-sig", newline="") as 파일:
        작성기 = csv.writer(파일)
        작성기.writerow(["항목", "합계(원)"])

        for 항목 in sorted(합계, key=합계.get, reverse=True):
            작성기.writerow([항목, 합계[항목]])

    print("저장 완료:", 파일명)


def 분석하고_출력하기(남김, 설정):
    """집계 결과를 화면에 출력하고 항목별 합계를 CSV로 저장한다."""
    단위 = 설정["단위"]
    합계, 건수, 최대 = 묶기(남김)

    print()
    print("[분류별 합계]")
    for 분류 in sorted(합계, key=lambda k: -합계[k]):
        print("  %-12s %10s %s" % (분류, format(합계[분류], ","), 단위))

    print()
    print("[분류별 건수]")
    for 분류 in sorted(건수, key=lambda k: -건수[k]):
        print("  %-12s %10s 건" % (분류, format(건수[분류], ",")))

    print()
    print("[분류별 최댓값]")
    for 분류 in sorted(최대, key=lambda k: -최대[k]):
        print("  %-12s %10s %s" % (분류, format(최대[분류], ","), 단위))

    print()
    if len(남김) > 0:
        전체합 = sum(합계.values())
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")

    합계_저장하기(합계)


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)


if __name__ == "__main__":
    main()
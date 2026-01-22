cmake_minimum_required(VERSION 3.8)
project(vehicle_navigation)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

# --- 수정 위치: install 명령을 ament_package() 위로 옮김 ---

# Python 스크립트를 실행 가능한 위치로 설치
install(PROGRAMS
  rasa_bridge.py
  DESTINATION lib/${PROJECT_NAME}
)

# 이 명령이 반드시 마지막에 와야 합니다!
ament_package()
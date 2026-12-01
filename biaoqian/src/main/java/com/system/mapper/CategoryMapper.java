package com.system.mapper;

import com.system.entity.Category;
import org.apache.ibatis.annotations.Param;
import java.util.List;

public interface CategoryMapper {
    List<Category> findAll();
    
    Category findById(@Param("id") Long id);
    
    int insert(Category category);
    
    int update(Category category);
    
    int deleteById(@Param("id") Long id);
    
    int countInfoByCategory(@Param("categoryId") Long categoryId);
    
    int countAll();
}

